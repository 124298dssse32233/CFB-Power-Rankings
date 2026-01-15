import React, { useState, useEffect } from 'react';
import { api, TeamData } from '../lib/api';

interface TeamPageProps {
  teamName: string;
}

const TeamPage: React.FC<TeamPageProps> = ({ teamName }) => {
  const [team, setTeam] = useState<TeamData | null>(null);
  const [tab, setTab] = useState<'overview' | 'stats' | 'schedule' | 'history'>('overview');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getTeam(teamName).then(data => {
      setTeam(data);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, [teamName]);

  if (loading) return <div className="flex justify-center items-center h-screen"><div className="animate-pulse text-4xl">🏈</div></div>;
  if (!team) return <div className="text-center py-20"><h2 className="text-3xl font-bold">Team not found</h2></div>;

  return (
    <div className="min-h-screen bg-gradient-to-br from-neutral-50 via-white to-neutral-100">
      {/* Hero */}
      <div className="relative overflow-hidden bg-gradient-to-br from-primary-900 via-primary-800 to-primary-700 text-white">
        <div className="absolute inset-0 opacity-10" style={{backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M30 0l30 30-30 30L0 30z' fill='%23ffffff' fill-opacity='0.1'/%3E%3C/svg%3E")`, backgroundSize: '30px 30px'}} />
        
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
          <div className="grid md:grid-cols-2 gap-12 items-center">
            <div>
              <div className="inline-block px-4 py-2 bg-white/20 backdrop-blur-sm rounded-full text-sm font-medium mb-4">
                {team.conference} • {team.division.toUpperCase()}
              </div>
              <h1 className="text-6xl font-display font-bold mb-4">{team.name}</h1>
              <div className="flex items-center space-x-6 text-2xl mb-6">
                <span className="font-bold">{team.record}</span>
                <span className="text-white/60">•</span>
                <span className="text-white/90">#{team.rank} Overall</span>
              </div>
              <p className="text-xl text-white/80">Power Rating: <span className="font-bold text-accent-300">{team.rating.toFixed(1)}</span></p>
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <StatCard label="Off Rating" value={team.stats.offensive_rating.toFixed(1)} />
              <StatCard label="Def Rating" value={team.stats.defensive_rating.toFixed(1)} />
              <StatCard label="PPG" value={team.stats.points_per_game.toFixed(1)} />
              <StatCard label="Opp PPG" value={team.stats.points_allowed.toFixed(1)} />
            </div>
          </div>
        </div>
        
        <div className="absolute bottom-0 left-0 right-0">
          <svg viewBox="0 0 1440 48" fill="none"><path d="M0 48h1440V0s-230 48-720 48S0 0 0 0v48z" fill="rgb(250, 250, 250)" /></svg>
        </div>
      </div>

      {/* Tabs */}
      <div className="sticky top-0 z-40 bg-white/80 backdrop-blur-lg border-b border-neutral-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8">
            {[
              { id: 'overview', label: 'Overview', icon: '📊' },
              { id: 'stats', label: 'Statistics', icon: '📈' },
              { id: 'schedule', label: 'Schedule', icon: '📅' },
              { id: 'history', label: 'History', icon: '📚' }
            ].map(t => (
              <button key={t.id} onClick={() => setTab(t.id as any)} className={`relative py-4 px-2 font-medium transition-colors ${tab === t.id ? 'text-primary-600' : 'text-neutral-600 hover:text-neutral-900'}`}>
                <span className="mr-2">{t.icon}</span>{t.label}
                {tab === t.id && <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-primary-600" />}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {tab === 'overview' && <OverviewTab team={team} />}
        {tab === 'stats' && <StatsTab team={team} />}
        {tab === 'schedule' && <ScheduleTab team={team} />}
        {tab === 'history' && <HistoryTab team={team} />}
      </div>
    </div>
  );
};

const StatCard: React.FC<{ label: string; value: string }> = ({ label, value }) => (
  <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
    <div className="text-sm text-white/60 mb-2">{label}</div>
    <div className="text-3xl font-display font-bold">{value}</div>
  </div>
);

const OverviewTab: React.FC<{ team: TeamData }> = ({ team }) => (
  <div className="space-y-8">
    <Section title="Season Trajectory" icon="📈">
      <div className="h-64">
        <svg className="w-full h-full">
          {[0, 25, 50, 75, 100].map(p => <line key={p} x1="0" x2="100%" y1={`${p}%`} y2={`${p}%`} stroke="#e5e7eb" strokeWidth="1" />)}
          <polyline
            points={team.ratingHistory.map((d, i) => {
              const x = (i / (team.ratingHistory.length - 1)) * 100;
              const max = Math.max(...team.ratingHistory.map(r => r.rating));
              const min = Math.min(...team.ratingHistory.map(r => r.rating));
              const y = 100 - ((d.rating - min) / (max - min)) * 100;
              return `${x}%,${y}%`;
            }).join(' ')}
            fill="none" stroke="rgb(99, 102, 241)" strokeWidth="3" strokeLinecap="round"
          />
        </svg>
      </div>
    </Section>

    <Section title="Signature Victories" icon="🏆">
      <div className="space-y-4">
        {team.bestWins.map((g, i) => <GameCard key={i} game={g} highlight="win" />)}
      </div>
    </Section>

    {team.notableLosses.length > 0 && (
      <Section title="Notable Setbacks" icon="😱">
        <div className="space-y-4">
          {team.notableLosses.map((g, i) => <GameCard key={i} game={g} highlight="loss" />)}
        </div>
      </Section>
    )}
  </div>
);

const StatsTab: React.FC<{ team: TeamData }> = ({ team }) => (
  <div className="space-y-8">
    <Section title="Offensive Metrics" icon="⚡">
      <div className="grid md:grid-cols-3 gap-6">
        <MetricCard label="Offensive Rating" value={team.stats.offensive_rating.toFixed(1)} />
        <MetricCard label="Points Per Game" value={team.stats.points_per_game.toFixed(1)} />
        <MetricCard label="Turnover Margin" value={team.stats.turnover_margin > 0 ? `+${team.stats.turnover_margin.toFixed(1)}` : team.stats.turnover_margin.toFixed(1)} />
      </div>
    </Section>
    
    <Section title="Defensive Metrics" icon="🛡️">
      <div className="grid md:grid-cols-2 gap-6">
        <MetricCard label="Defensive Rating" value={team.stats.defensive_rating.toFixed(1)} />
        <MetricCard label="Points Allowed" value={team.stats.points_allowed.toFixed(1)} />
      </div>
    </Section>
  </div>
);

const ScheduleTab: React.FC<{ team: TeamData }> = ({ team }) => {
  const completed = team.schedule.filter(g => g.result !== 'upcoming');
  const upcoming = team.schedule.filter(g => g.result === 'upcoming');

  return (
    <div className="space-y-8">
      {upcoming.length > 0 && (
        <Section title="Upcoming Games" icon="🔮">
          <div className="space-y-4">
            {upcoming.map((g, i) => <GameCard key={i} game={g} showProb />)}
          </div>
        </Section>
      )}

      <Section title="Completed Games" icon="📋">
        <div className="space-y-4">
          {completed.map((g, i) => <GameCard key={i} game={g} />)}
        </div>
      </Section>
    </div>
  );
};

const HistoryTab: React.FC<{ team: TeamData }> = ({ team }) => (
  <Section title="Season Overview" icon="📚">
    <div className="prose prose-lg max-w-none">
      <p className="text-neutral-700 leading-relaxed">
        {team.name} enters as the #{team.rank} ranked team with a power rating of {team.rating.toFixed(1)}.
        Their {team.wins}-{team.losses} record reflects {team.wins > team.losses ? 'consistent excellence' : 'a competitive season'}.
      </p>
      <p className="text-neutral-700 leading-relaxed mt-4">
        Offensively rating at {team.stats.offensive_rating.toFixed(1)}, averaging {team.stats.points_per_game.toFixed(1)} PPG.
        Defensively allowing {team.stats.points_allowed.toFixed(1)} PPG.
      </p>
    </div>
  </Section>
);

const Section: React.FC<{ title: string; icon: string; children: React.ReactNode }> = ({ title, icon, children }) => (
  <div className="bg-white rounded-2xl shadow-lg p-8">
    <h2 className="text-2xl font-display font-bold text-neutral-900 mb-6 flex items-center">
      <span className="mr-3 text-3xl">{icon}</span>{title}
    </h2>
    {children}
  </div>
);

const GameCard: React.FC<{ game: any; highlight?: 'win' | 'loss'; showProb?: boolean }> = ({ game, highlight, showProb }) => {
  const colors = { win: 'border-l-accent-500 bg-accent-50', loss: 'border-l-red-500 bg-red-50' };
  return (
    <div className={`border-l-4 ${highlight ? colors[highlight] : 'border-l-neutral-300 bg-neutral-50'} rounded-lg p-6`}>
      <div className="flex items-center justify-between">
        <div className="flex-1">
          <div className="flex items-center space-x-4">
            <div className="text-sm text-neutral-600">
              {game.location === 'home' && '🏠 vs'}
              {game.location === 'away' && '✈️ @'}
              {game.location === 'neutral' && '⚖️ vs'}
            </div>
            <div className="font-display font-bold text-xl text-neutral-900">{game.opponent}</div>
          </div>
          <div className="mt-2 text-sm text-neutral-600">{game.date}</div>
        </div>
        <div className="text-right">
          {game.score && <div className="text-2xl font-display font-bold text-neutral-900 mb-1">{game.score}</div>}
          {showProb && game.winProb && <div className="text-sm text-neutral-600">{game.winProb}% win prob</div>}
        </div>
      </div>
    </div>
  );
};

const MetricCard: React.FC<{ label: string; value: string }> = ({ label, value }) => (
  <div className="bg-gradient-to-br from-neutral-50 to-white border border-neutral-200 rounded-xl p-6">
    <div className="text-sm font-medium text-neutral-600 mb-2">{label}</div>
    <div className="text-4xl font-display font-bold text-neutral-900">{value}</div>
  </div>
);

export default TeamPage;
