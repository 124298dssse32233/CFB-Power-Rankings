import React, { useState, useEffect } from 'react';
import { api } from '../lib/api';

interface Prediction {
  id: string;
  homeTeam: string;
  awayTeam: string;
  homeWinProb: number;
  awayWinProb: number;
  spread: number;
  date: string;
  venue: string;
  confidence: 'high' | 'medium' | 'low';
  upsetPotential: boolean;
}

const PredictionsPage: React.FC = () => {
  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [filter, setFilter] = useState<'all' | 'upset' | 'high-confidence'>('all');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getPredictions().then(data => {
      setPredictions(data);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, []);

  const filtered = predictions.filter(p => {
    if (filter === 'upset') return p.upsetPotential;
    if (filter === 'high-confidence') return p.confidence === 'high';
    return true;
  });

  return (
    <div className="min-h-screen bg-gradient-to-br from-neutral-50 via-white to-neutral-100">
      {/* Header */}
      <div className="bg-white border-b border-neutral-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <h1 className="text-4xl font-display font-bold text-neutral-900 mb-6">Game Predictions</h1>
          
          <div className="flex space-x-2">
            {[
              { id: 'all', label: 'All Games' },
              { id: 'upset', label: '🔥 Upset Alerts' },
              { id: 'high-confidence', label: '💯 High Confidence' }
            ].map(f => (
              <button
                key={f.id}
                onClick={() => setFilter(f.id as any)}
                className={`px-4 py-2 rounded-lg font-medium transition ${
                  filter === f.id 
                    ? 'bg-primary-600 text-white' 
                    : 'bg-neutral-100 text-neutral-600 hover:bg-neutral-200'
                }`}
              >
                {f.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Predictions List */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {loading ? (
          <div className="text-center py-20"><div className="animate-pulse text-4xl">🏈</div></div>
        ) : (
          <div className="space-y-4">
            {filtered.map((p, i) => (
              <div key={i} className="bg-white rounded-2xl shadow-lg p-6 hover:shadow-xl transition">
                <div className="flex items-center justify-between mb-4">
                  <div className="text-sm text-neutral-600">{p.date} • {p.venue}</div>
                  {p.upsetPotential && (
                    <span className="px-3 py-1 bg-red-100 text-red-700 rounded-full text-xs font-bold">
                      🔥 UPSET ALERT
                    </span>
                  )}
                </div>

                <div className="grid grid-cols-[1fr_auto_1fr] gap-6 items-center">
                  {/* Away Team */}
                  <div className="text-right">
                    <div className="font-display font-bold text-2xl text-neutral-900 mb-2">{p.awayTeam}</div>
                    <div className="text-3xl font-bold text-neutral-600">{p.awayWinProb}%</div>
                    <div className="text-xs text-neutral-500">Win Probability</div>
                  </div>

                  {/* VS */}
                  <div className="text-center">
                    <div className="text-2xl font-bold text-neutral-400">@</div>
                  </div>

                  {/* Home Team */}
                  <div className="text-left">
                    <div className="font-display font-bold text-2xl text-neutral-900 mb-2">{p.homeTeam}</div>
                    <div className="text-3xl font-bold text-primary-600">{p.homeWinProb}%</div>
                    <div className="text-xs text-neutral-500">Win Probability</div>
                  </div>
                </div>

                {/* Probability Bar */}
                <div className="mt-6 relative h-3 bg-neutral-200 rounded-full overflow-hidden">
                  <div 
                    className="absolute left-0 top-0 h-full bg-gradient-to-r from-neutral-400 to-primary-600 transition-all"
                    style={{ width: `${p.homeWinProb}%` }}
                  />
                </div>

                {/* Additional Info */}
                <div className="mt-4 flex items-center justify-between text-sm">
                  <div className="text-neutral-600">
                    Spread: <span className="font-bold">{p.spread > 0 ? '+' : ''}{p.spread}</span>
                  </div>
                  <div className={`px-3 py-1 rounded-full text-xs font-medium ${
                    p.confidence === 'high' ? 'bg-accent-100 text-accent-700' :
                    p.confidence === 'medium' ? 'bg-blue-100 text-blue-700' :
                    'bg-neutral-100 text-neutral-700'
                  }`}>
                    {p.confidence} confidence
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default PredictionsPage;
