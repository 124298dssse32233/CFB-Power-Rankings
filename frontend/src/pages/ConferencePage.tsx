import React, { useState, useEffect } from 'react';
import { api } from '../lib/api';

interface ConferenceData {
  name: string;
  division: string;
  standings: Standing[];
  avgRating: number;
  topTeam: string;
  keyMatchups: Matchup[];
  trends: { week: number; avgRating: number }[];
}

interface Standing {
  rank: number;
  team: string;
  conferenceRecord: string;
  overallRecord: string;
  rating: number;
  trend: number;
}

interface Matchup {
  team1: string;
  team2: string;
  date: string;
  importance: number;
}

const ConferencePage: React.FC<{ conferenceName: string }> = ({ conferenceName }) => {
  const [conf, setConf] = useState<ConferenceData | null>(null);
  const [sortBy, setSortBy] = useState<'rank' | 'rating' | 'record'>('rank');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getConference(conferenceName).then(data => {
      setConf(data);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, [conferenceName]);

  if (loading) return <div className="flex justify-center items-center h-screen"><div className="animate-pulse text-4xl">🏈</div></div>;
  if (!conf) return <div className="text-center py-20"><h2 className="text-3xl font-bold">Conference not found</h2></div>;

  const sorted = [...conf.standings].sort((a, b) => {
    if (sortBy === 'rating') return b.rating - a.rating;
    if (sortBy === 'rank') return a.rank - b.rank;
    return 0;
  });

  return (
    <div className="min-h-screen bg-gradient-to-br from-neutral-50 via-white to-neutral-100">
      {/* Hero */}
      <div className="relative overflow-hidden bg-gradient-to-br from-primary-900 via-primary-800 to-primary-700 text-white">
        <div className="absolute inset-0 opacity-10" style={{backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M30 0l30 30-30 30L0 30z' fill='%23ffffff' fill-opacity='0.1'/%3E%3C/svg%3E")`, backgroundSize: '30px 30px'}} />
        
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
          <div className="text-center">
            <div className="inline-block px-4 py-2 bg-white/20 backdrop-blur-sm rounded-full text-sm font-medium mb-4">
              {conf.division.toUpperCase()} Conference
            </div>
            <h1 className="text-6xl font-display font-bold mb-6">{conf.name}</h1>
            <div className="flex justify-center items-center space-x-8 text-xl">
              <div>
                <div className="text-accent-300 font-bold text-3xl">{conf.avgRating.toFixed(1)}</div>
                <div className="text-white/80">Avg Rating</div>
              </div>
              <div className="text-white/60">•</div>
              <div>
                <div className="text-accent-300 font-bold text-3xl">{conf.topTeam}</div>
                <div className="text-white/80">Top Team</div>
              </div>
            </div>
          </div>
        </div>
        
        <div className="absolute bottom-0 left-0 right-0">
          <svg viewBox="0 0 1440 48" fill="none"><path d="M0 48h1440V0s-230 48-720 48S0 0 0 0v48z" fill="rgb(250, 250, 250)" /></svg>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-8">
        {/* Standings */}
        <Section title="Standings" icon="🏆">
          <div className="mb-4 flex space-x-2">
            {['rank', 'rating', 'record'].map(s => (
              <button key={s} onClick={() => setSortBy(s as any)} className={`px-4 py-2 rounded-lg font-medium transition ${sortBy === s ? 'bg-primary-600 text-white' : 'bg-neutral-100 text-neutral-600 hover:bg-neutral-200'}`}>
                Sort by {s}
              </button>
            ))}
          </div>
          
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-neutral-200">
                  <th className="text-left py-4 px-4 text-sm font-medium text-neutral-600">Rank</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-neutral-600">Team</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-neutral-600">Conf</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-neutral-600">Overall</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-neutral-600">Rating</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-neutral-600">Trend</th>
                </tr>
              </thead>
              <tbody>
                {sorted.map((s, i) => (
                  <tr key={i} className="border-b border-neutral-100 hover:bg-neutral-50 transition">
                    <td className="py-4 px-4 font-bold text-neutral-400">#{s.rank}</td>
                    <td className="py-4 px-4 font-display font-bold text-neutral-900">{s.team}</td>
                    <td className="py-4 px-4 text-neutral-700">{s.conferenceRecord}</td>
                    <td className="py-4 px-4 text-neutral-700">{s.overallRecord}</td>
                    <td className="py-4 px-4 font-mono font-bold text-neutral-900">{s.rating}</td>
                    <td className={`py-4 px-4 ${s.trend > 0 ? 'text-accent-600' : s.trend < 0 ? 'text-red-600' : 'text-neutral-400'}`}>
                      {s.trend > 0 ? '↑' : s.trend < 0 ? '↓' : '–'} {Math.abs(s.trend)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>

        {/* Conference Strength Trend */}
        <Section title="Conference Strength Over Time" icon="📈">
          <div className="h-64">
            <svg className="w-full h-full">
              {[0, 25, 50, 75, 100].map(p => <line key={p} x1="0" x2="100%" y1={`${p}%`} y2={`${p}%`} stroke="#e5e7eb" strokeWidth="1" />)}
              <polyline
                points={conf.trends.map((d, i) => {
                  const x = (i / (conf.trends.length - 1)) * 100;
                  const max = Math.max(...conf.trends.map(t => t.avgRating));
                  const min = Math.min(...conf.trends.map(t => t.avgRating));
                  const y = 100 - ((d.avgRating - min) / (max - min)) * 100;
                  return `${x}%,${y}%`;
                }).join(' ')}
                fill="none" stroke="rgb(99, 102, 241)" strokeWidth="3" strokeLinecap="round"
              />
            </svg>
          </div>
        </Section>

        {/* Key Matchups */}
        <Section title="Key Matchups" icon="⚔️">
          <div className="space-y-4">
            {conf.keyMatchups.map((m, i) => (
              <div key={i} className="border border-neutral-200 rounded-lg p-6 hover:border-primary-300 hover:shadow-md transition">
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="font-display font-bold text-xl text-neutral-900">
                      {m.team1} <span className="text-neutral-400">vs</span> {m.team2}
                    </div>
                    <div className="text-sm text-neutral-600 mt-2">{m.date}</div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-neutral-600">Importance</div>
                    <div className="text-2xl font-bold text-accent-600">{(m.importance * 100).toFixed(0)}%</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </Section>
      </div>
    </div>
  );
};

const Section: React.FC<{ title: string; icon: string; children: React.ReactNode }> = ({ title, icon, children }) => (
  <div className="bg-white rounded-2xl shadow-lg p-8">
    <h2 className="text-2xl font-display font-bold text-neutral-900 mb-6 flex items-center">
      <span className="mr-3 text-3xl">{icon}</span>{title}
    </h2>
    {children}
  </div>
);

export default ConferencePage;
