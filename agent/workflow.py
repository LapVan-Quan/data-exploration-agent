from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Dict, Optional, Any, Annotated, Sequence
from .retrieval_agent import RetrievalAgent
from .sql_generation_agent import SQLGenerationAgent
from .response_generation_agent import ResponseGenerationAgent
from .plot_agent import PlotAgent
from .fail_classification_agent import FailClassificationAgent
from .sql_correction_agent import SQLCorrectionAgent
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, AIMessage
from langgraph.graph.ui import AnyUIMessage, ui_message_reducer, push_ui_message
from utils import HybridRetriever, DatabaseConnector
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from config import MAX_RETRY, SEARCH_K
import json
import uuid
import altair as alt

class AgentState(TypedDict):
    question: str
    messages: Annotated[Sequence[BaseMessage], add_messages]
    ui: Annotated[Sequence[AnyUIMessage], ui_message_reducer]
    schema_context: str
    query: Optional[str]
    result: dict
    answer: Optional[str]
    plot_info: Optional[dict]
    error: Optional[str]
    is_retry: Optional[bool]
    retry_count: Optional[int]
    fail_type: Optional[str]
    
    

class Workflow():
    def __init__(self, retriever: HybridRetriever, db_uri: str):
        self.sql_generator = SQLGenerationAgent()
        self.response_generator = ResponseGenerationAgent()
        self.plot_info_generator = PlotAgent()
        self.fail_classifier = FailClassificationAgent()
        self.sql_correction = SQLCorrectionAgent()
        self.retriever = retriever
        self.db = DatabaseConnector(db_uri)
        

    def build(self):
        workflow = StateGraph(AgentState)
        
        # add nodes
        workflow.add_node("retrieval_node", self._retrieval_node)
        workflow.add_node("sql_generation_node", self._sql_generation_node)
        workflow.add_node("sql_execution_node", self._sql_execution_node)
        workflow.add_node("response_generation_node", self._response_generation_node)
        workflow.add_node("plot_info_generation_node", self._plot_info_generation_node)
        workflow.add_node("table_generation_node", self._table_generation_node)
        workflow.add_node("plot_node", self._plot_node)
        workflow.add_node("fail_classification_node", self._fail_classification_node)
        workflow.add_node("sql_correction_node", self._sql_correction_node)

        # set entry node
        workflow.set_entry_point("retrieval_node")

        # add edges
        workflow.add_edge("retrieval_node", "sql_generation_node")
        workflow.add_conditional_edges(
            "sql_generation_node",
            self._check_relevant,
            {
                "no": "response_generation_node",
                "yes": "sql_execution_node"
            }
        )
        workflow.add_conditional_edges(
            "sql_execution_node",
            self._check_fail,
            {
                "no": "plot_info_generation_node",
                "yes": "fail_classification_node",
                "fail": "response_generation_node"
            }
        )
        workflow.add_conditional_edges(
            "fail_classification_node",
            self._decide_retry,
            {
                "RETRIEVAL": "retrieval_node",
                "SYNTAX": "sql_correction_node",
                "UNKNOWN": "response_generation_node"
            }
        )
        workflow.add_edge("sql_correction_node", "sql_execution_node")
        workflow.add_conditional_edges(
            "plot_info_generation_node",
            self._decide_plot,
            {
                "no": "table_generation_node",
                "yes": "plot_node"
            }
        )
        workflow.add_edge("table_generation_node", "response_generation_node")
        workflow.add_edge("plot_node", "response_generation_node")
        workflow.add_edge("response_generation_node", END)

        return workflow.compile()
    
    
    # Routing edges
    def _check_relevant(self, state: AgentState):
        """
        Check if question is relevant or not
        """
        is_relevant = "no" if (state["query"] == "NONE" or state["query"] == None) else "yes"
        return is_relevant

    def _decide_plot(self, state: AgentState):
        """
        Check if chart is needed or not
        """
        decision = "no" if state["plot_info"] == None else "yes"
        return decision
    
    def _check_fail(self, state: AgentState):
        """
        Check if SQL execution is failed
        """
        print(state.get("retry_count"))
        if state.get("retry_count", 0) <= MAX_RETRY:
            return "no" if state["error"] == None else "yes"
        else:
            return "fail"
    
    def _decide_retry(self, state: AgentState):
        """
        Route to correct fail handling node
        """
        return state["fail_type"]


    # Nodes
    def _retrieval_node(self, state: AgentState):
        """
        Retrieve related database schemas
        """
        retry_count = state.get("retry_count", 0)
        if retry_count > 0:
            self.retriever.set_k(SEARCH_K + retry_count**2)
        message = state["messages"][-1].content[-1]["text"]
        schema_context = self.retriever.retrieve(message)
        print(len(schema_context))
        return {
            "question": message,
            "schema_context": schema_context 
        }
    
    def _sql_generation_node(self, state: AgentState):
        """
        Generate SQL query to answer the question
        """
        sql_query = self.sql_generator.generate(
            schema_context=state["schema_context"],
            question=state["messages"][-1].content[-1]["text"]
        )

        return { **state, "query": sql_query }
    
    def _sql_execution_node(self, state: AgentState):
        """
        Execute the SQL query
        """
        try:
            with self.db.get_engine().connect() as conn:
                print(state["query"])
                result = conn.execute(text(state["query"]))
                columns = list(result.keys())
                rows = [list(row) for row in result.fetchall()]
                sql_result = {
                    "columns": columns,
                    "rows": rows
                }
                return {
                    **state,
                    "result": sql_result, 
                    "error": None 
                }
        except SQLAlchemyError as e:
            return {
                **state,
                "result": None, 
                "error": str(e) 
            }
        
    def _response_generation_node(self, state: AgentState):
        """
        Make analysis and format the final answer in natural language
        """
        answer = self.response_generator.generate(
            state["question"], 
            state.get("result", "")
        )
        
        return { 
            **state, 
            "messages": [AIMessage(answer)],
            "query": None,
            "result": None,
            "retry_count": 0,
            "error": None 
        }
    
    def _plot_info_generation_node(self, state: AgentState):
        """
        Generate plot config
        """
        question = state["question"]
        data = state["result"]
        result = self.plot_info_generator.generate(question, data)
        
        if result.strip() == "NO_PLOT":
            plot_info = None
        else:
            plot_info = json.loads(result)

        print(plot_info)
        
        return { **state, "plot_info": plot_info }
    
    def _plot_node(self, state: AgentState):
        """
        Generate the chart and send it to Chat UI
        """
        def _prepare_plot_data(sql_result, plot_info):
            data = {
                "x": [],
                "y": [],
                "type": plot_info["plot_type"]
            }
            column_lists = {
                col: list(values)
                for col, values in zip(sql_result["columns"], zip(*sql_result["rows"]))
            }
            for key, value in column_lists.items():
                if key.lower() == plot_info["x_label"].lower():
                    data["x"] = value
                elif key.lower() == plot_info["y_label"].lower():
                    data["y"] = value
            return data
        
        message = AIMessage(
            id=str(uuid.uuid4()),
            content="Here is the graph"
        )

        sql_result = state["result"]
        plot_info = state["plot_info"]
        
        data = _prepare_plot_data(sql_result, plot_info)
        print(data)

        ui_msg = push_ui_message(
            "plot",  
            #Props          
            {
                "data": [data],
                "config": plot_info
            },
            message=message
        )

        return { 
            **state,
            "messages": [message],
            "ui": [ui_msg] 
        }

    def _fail_classification_node(self, state: AgentState):
        """
        Classify fail type
        """
        fail_type = self.fail_classifier.classify(
            state["query"], 
            state["schema_context"], 
            state["error"]
        )
        retry_count = state.get("retry_count", 0) + 1

        return { 
            **state, 
            "fail_type": fail_type, 
            "retry_count": retry_count 
        }
    
    def _sql_correction_node(self, state: AgentState):
        """
        Correct the SQL query
        """
        correct_sql = self.sql_correction.correct(state["query"], state["error"])

        return { **state, "query": correct_sql }

    def _table_generation_node(self, state: AgentState):
        """
        Generate table and send it to Chat UI
        """
        message = AIMessage(
            id=str(uuid.uuid4()),
            content="Data found:"
        )
        
        data = state["result"]
        print(data)

        ui_msg = push_ui_message(
            "table",  
            #Props          
            {
                "data": data
            },
            message=message
        )

        return { 
            **state,
            "messages": [message],
            "ui": [ui_msg] 
        }
    