import React, { useState, useEffect } from 'react';
import { api } from '../lib/api';

interface Narrative {
  id: string;
  type: 'hot_take' | 'game_preview' | 'team_story' | 'stat_alert';
  title: string;
  content: string;
  team?: string;
  date: string;
  importance: number;
}

const InsightsPage: React.FC = () => {
  const [narratives, setNarratives] = useState<Narrative[]>([]);
  const [filter, setFilter] = useState<'all' | 'hot_take' | 'game_preview' | 'team_story' | 'stat_alert'>('all');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getNarratives(filter === 'all' ? undefined : filter).then(data => {
      setNarratives(data);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, [filter]);

  const typeColors = {
    hot_take: 'bg-red-100 text-red-700',
    game_preview: 'bg-blue-100 text-blue-700',
    team_story: 'bg-purple-100 text-purple-700',
    stat_alert: 'bg-accent-100 text-accent-700',
  };

  const typeIcons = {
    hot_take: '🔥',
    game_preview: '🎮',
    team_story: '📖',
    stat_alert: '📊',
  };

  const typeLabels = {
    hot_take: 'Hot Take',
    game_preview: 'Game Preview',
    team_story: 'Team Story',
    stat_alert: 'Statistical Alert',
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-neutral-50 via-white to-neutral-100">
      {/* Header */}
      <div className="bg-white border-b border-neutral-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <h1 className="text-4xl font-display font-bold text-neutral-900 mb-6">AI-Powered Insights</h1>
          <p className="text-neutral-600 mb-6">
            Discover interesting stories, statistical anomalies, and analytical insights powered by AI
          </p>
          
          <div className="flex flex-wrap gap-2">
            {[
              { id: 'all', label: 'All Insights' },
              { id: 'hot_take', label: '🔥 Hot Takes' },
              { id: 'game_preview', label: '🎮 Game Previews' },
              { id: 'team_story', label: '📖 Team Stories' },
              { id: 'stat_alert', label: '📊 Stat Alerts' }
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

      {/* Narratives Grid */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {loading ? (
          <div className="text-center py-20"><div className="animate-pulse text-4xl">🏈</div></div>
        ) : (
          <div className="grid md:grid-cols-2 gap-6">
            {narratives.map((n, i) => (
              <div key={i} className="bg-white rounded-2xl shadow-lg p-8 hover:shadow-xl transition">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center space-x-2">
                    <span className={`px-3 py-1 rounded-full text-xs font-bold ${typeColors[n.type]}`}>
                      {typeIcons[n.type]} {typeLabels[n.type]}
                    </span>
                    {n.team && (
                      <span className="text-xs text-neutral-500">• {n.team}</span>
                    )}
                  </div>
                  <div className="text-xs text-neutral-400">{n.date}</div>
                </div>

                <h3 className="font-display font-bold text-2xl text-neutral-900 mb-4">
                  {n.title}
                </h3>

                <p className="text-neutral-700 leading-relaxed mb-4">
                  {n.content}
                </p>

                {n.importance > 0.7 && (
                  <div className="flex items-center space-x-2 text-sm">
                    <div className="flex-1 h-2 bg-neutral-200 rounded-full overflow-hidden">
                      <div 
                        className="h-full bg-accent-500 transition-all"
                        style={{ width: `${n.importance * 100}%` }}
                      />
                    </div>
                    <span className="text-xs font-medium text-neutral-600">
                      High Priority
                    </span>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {!loading && narratives.length === 0 && (
          <div className="text-center py-20">
            <div className="text-6xl mb-4">📰</div>
            <h2 className="text-2xl font-display font-bold text-neutral-900 mb-2">
              No insights yet
            </h2>
            <p className="text-neutral-600">
              Check back soon for AI-generated stories and analysis
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default InsightsPage;
