import React, { useState, useEffect } from 'react';
import { api, Ranking } from '../lib/api';

const RankingsPage: React.FC = () => {
  const [rankings, setRankings] = useState<Ranking[]>([]);
  const [division, setDivision] = useState<string>('all');
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    setLoading(true);
    api.getRankings(division === 'all' ? undefined : division).then(data => {
      setRankings(data);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, [division]);

  const filtered = rankings.filter(r => 
    r.team.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="min-h-screen bg-gradient-to-br from-neutral-50 via-white to-neutral-100">
      {/* Header */}
      <div className="bg-white border-b border-neutral-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <h1 className="text-4xl font-display font-bold text-neutral-900 mb-6">Universal Power Rankings</h1>
          
          <div className="flex flex-col sm:flex-row gap-4">
            <input
              type="text"
              placeholder="Search teams..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="flex-1 px-4 py-2 border border-neutral-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
            
            <div className="flex space-x-2">
              {['all', 'FBS', 'FCS', 'D2', 'D3'].map(d => (
                <button
                  key={d}
                  onClick={() => setDivision(d)}
                  className={`px-4 py-2 rounded-lg font-medium transition ${
                    division === d 
                      ? 'bg-primary-600 text-white' 
                      : 'bg-neutral-100 text-neutral-600 hover:bg-neutral-200'
                  }`}
                >
                  {d === 'all' ? 'All' : d}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Rankings List */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {loading ? (
          <div className="text-center py-20"><div className="animate-pulse text-4xl">🏈</div></div>
        ) : (
          <div className="bg-white rounded-2xl shadow-lg overflow-hidden">
            <div className="divide-y divide-neutral-100">
              {filtered.map((r, i) => (
                <div key={i} className="flex items-center justify-between p-6 hover:bg-neutral-50 transition cursor-pointer">
                  <div className="flex items-center space-x-6 flex-1">
                    <div className="text-3xl font-display font-bold text-neutral-400 w-16">#{r.rank}</div>
                    <div className="flex-1">
                      <div className="font-display font-bold text-xl text-neutral-900">{r.team}</div>
                      <div className="flex items-center space-x-2 mt-1">
                        <span className={`text-xs px-2 py-1 rounded ${
                          r.division === 'FBS' ? 'bg-blue-100 text-blue-700' :
                          r.division === 'FCS' ? 'bg-purple-100 text-purple-700' :
                          r.division === 'D2' ? 'bg-orange-100 text-orange-700' :
                          'bg-green-100 text-green-700'
                        }`}>
                          {r.division}
                        </span>
                        {r.fbs_equiv && (
                          <span className="text-xs text-neutral-500">
                            #{r.fbs_equiv} FBS equivalent
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-8">
                    <div className="text-right">
                      <div className="font-mono font-bold text-2xl text-neutral-900">{r.rating}</div>
                      <div className="text-xs text-neutral-500">Power Rating</div>
                    </div>
                    
                    <div className={`flex items-center space-x-1 text-lg ${
                      r.change > 0 ? 'text-accent-600' : r.change < 0 ? 'text-red-600' : 'text-neutral-400'
                    }`}>
                      {r.change > 0 ? '↑' : r.change < 0 ? '↓' : '–'}
                      <span className="font-medium">{Math.abs(r.change)}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default RankingsPage;
