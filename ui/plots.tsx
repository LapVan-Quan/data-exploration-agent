// npm i react-plotly.js plotly.js (in UI folder if self-hosting)
import React from 'react';
import Plotly from 'react-plotly.js';
import './plots.css'

interface PlotProps {
  data: Array<{
    x: any[];
    y: number[];
    type?: string;
    mode?: string;
    name?: string;
  }>;
  config: {
    plot_type: 'scatter' | 'bar' | 'line' | 'pie' | 'histogram' | 'area';
    x_label?: string;
    y_label?: string;
    title: string;
  };
}

const Plot: React.FC<PlotProps> = ({ data, config }) => {
    const { plot_type, x_label, y_label, title } = config;

    return (
        <div className="w-full overflow-hidden"
        >
            <h3 className="text-lg font-semibold text-gray-900">{title} {plot_type} chart</h3>
            <Plotly
            data={data}
            style={{ width: '100%', height: '100%' }}
            layout={{
                title: { text: title, font: { size: 18 } },
                xaxis: { title: x_label || 'X' },
                yaxis: { title: y_label || 'Y' },
                legend: {
                    x: 0,
                    y: 1
                },
                height: 500
            }}
            config={{
                displayModeBar: false,
                staticPlot: true
            }}
            />
        </div>
    );
};


interface SqlResultTableProps {
  data: {
    columns: string[];
    rows: (string | number | null)[][];
  };
  caption?: string;
}

const SqlResultTable: React.FC<SqlResultTableProps> = ({ data, caption }) => {
  const { columns, rows } = data;

  if (!rows || rows.length === 0) {
    return <div className="text-gray-500 italic">No results found</div>;
  }

  return (
    <div className="overflow-x-auto">
      <table className="min-w-full border border-gray-300 border-collapse text-sm">
        {caption && (
          <caption className="caption-top text-left px-2 py-2 font-semibold text-gray-700">
            {caption}
          </caption>
        )}

        <thead className="bg-gray-100">
          <tr>
            {columns.map((col) => (
              <th
                key={col}
                className="border border-gray-300 px-3 py-2 text-left font-medium text-gray-700"
              >
                {col}
              </th>
            ))}
          </tr>
        </thead>

        <tbody>
          {rows.map((row, rowIdx) => (
            <tr
              key={rowIdx}
              className={rowIdx % 2 === 0 ? "bg-white" : "bg-gray-50"}
            >
              {row.map((cell, cellIdx) => (
                <td
                  key={cellIdx}
                  className="border border-gray-300 px-3 py-2 text-gray-800"
                >
                  {cell ?? "—"}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default {
  plot: Plot,
  table: SqlResultTable
};