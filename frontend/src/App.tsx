import React, { useState, useEffect } from 'react';
import './styles/globals.css';

function App() {
  const [rankings, setRankings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch('http://localhost:8000/rankings')
      .then(res => res.json())
      .then(data => {
        setRankings(data.slice(0, 25)); // Top 25
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-neutral-50 via-white to-neutral-100">
      <nav className="bg-white border-b border-neutral-200 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <h1 className="text-2xl font-bold text-blue-600">CFB Power Index</h1>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="text-center mb-12">
          <h2 className="text-5xl font-bold text-neutral-900 mb-4">
            Universal Power Rankings
          </h2>
          <p className="text-xl text-neutral-600">
            All divisions ranked together
          </p>
        </div>

        <div className="bg-white rounded-2xl shadow-lg p-8">
          <h3 className="text-2xl font-bold text-neutral-900 mb-6">Top 25 Teams</h3>
          
          {loading && (
            <div className="text-center py-8">
              <div className="text-4xl animate-pulse">🏈</div>
              <p className="mt-4 text-neutral-600">Loading rankings...</p>
            </div>
          )}

          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <p className="text-red-800">Error: {error}</p>
              <p className="text-sm text-red-600 mt-2">Make sure backend is running on port 8000</p>
            </div>
          )}

          {!loading && !error && rankings.length === 0 && (
            <div className="text-center py-8">
              <p className="text-neutral-600">No rankings data available</p>
            </div>
          )}

          {!loading && !error && rankings.length > 0 && (
            <div className="space-y-2">
              {rankings.map((team, idx) => (
                <div key={idx} className="flex items-center justify-between p-4 hover:bg-neutral-50 rounded-lg transition">
                  <div className="flex items-center space-x-4 flex-1">
                    <div className="text-2xl font-bold text-neutral-400 w-12">
                      #{team.rank}
                    </div>
                    <div className="flex-1">
                      <div className="font-bold text-lg text-neutral-900">{team.team}</div>
                      <div className="flex items-center space-x-2 mt-1">
                        <span className={`text-xs px-2 py-1 rounded ${
                          team.division === 'FBS' ? 'bg-blue-100 text-blue-700' :
                          team.division === 'FCS' ? 'bg-purple-100 text-purple-700' :
                          team.division === 'D2' ? 'bg-orange-100 text-orange-700' :
                          'bg-green-100 text-green-700'
                        }`}>
                          {team.division}
                        </span>
                        {team.fbs_equiv && (
                          <span className="text-xs text-neutral-500">
                            #{team.fbs_equiv} FBS equivalent
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                  
                  <div className="text-right">
                    <div className="font-mono font-bold text-xl text-neutral-900">{team.rating}</div>
                    <div className="text-xs text-neutral-500">Power Rating</div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {!loading && !error && rankings.length > 0 && (
          <div className="mt-8 text-center">
            <p className="text-sm text-neutral-600">
              ✓ Showing top 25 of {rankings.length}+ teams across all divisions
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
