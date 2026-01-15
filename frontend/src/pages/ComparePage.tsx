import React, { useState, useEffect } from 'react';
import { api } from '../lib/api';

interface ComparisonData {
  team1: {
    name: string;
    rating: number;
    rank: number;
    stats: any;
  };
  team2: {
    name: string;
    rating: number;
    rank: number;
    stats: any;
  };
  matchup: {
    team1WinProb: number;
    team2WinProb: number;
    spread: number;
    neutralSite: boolean;
  };
  historicalRecord: {
    team1Wins: number;
    team2Wins: number;
    lastMeeting?: string;
  };
}

const ComparePage: React.FC = () => {
  const [team1Search, setTeam1Search] = useState('');
  const [team2Search, setTeam2Search] = useState('');
  const [comparison, setComparison] = useState<ComparisonData | null>(null);
  const [loading, setLoading] = useState(false);

  const handleCompare = async () => {
    if (!team1Search || !team2Search) return;
    setLoading(true);
    try {
      const data = await api.compareTeams(team1Search, team2Search);
      setComparison(data);
    } catch (error) {
      console.error('Comparison failed:', error);
    }
    setLoading(false);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-neutral-50 via-white to-neutral-100">
      {/* Header */}
      <div className="bg-white border-b border-neutral-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <h1 className="text-4xl font-display font-bold text-neutral-900 mb-6">Compare Teams</h1>
          
          <div className="grid md:grid-cols-[1fr_auto_1fr] gap-4 items-center">
            <input
              type="text"
              placeholder="Team 1"
              value={team1Search}
              onChange={(e) => setTeam1Search(e.target.value)}
              className="px-4 py-3 border border-neutral-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
            
            <div className="text-center text-2xl font-bold text-neutral-400">VS</div>
            
            <input
              type="text"
              placeholder="Team 2"
              value={team2Search}
              onChange={(e) => setTeam2Search(e.target.value)}
              className="px-4 py-3 border border-neutral-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>

          <button
            onClick={handleCompare}
            disabled={!team1Search || !team2Search || loading}
            className="w-full mt-4 px-6 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition disabled:opacity-50 disabled:cursor-not-allowed font-medium"
          >
            {loading ? 'Analyzing...' : 'Compare Teams'}
          </button>
        </div>
      </div>

      {/* Comparison Results */}
      {comparison && (
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
          {/* Win Probability */}
          <div className="bg-white rounded-2xl shadow-lg p-8">
            <h2 className="text-2xl font-display font-bold text-neutral-900 mb-6 text-center">
              Head-to-Head Matchup
            </h2>
            
            <div className="grid md:grid-cols-3 gap-8 items-center mb-6">
              <div className="text-center">
                <div className="font-display font-bold text-3xl text-neutral-900 mb-2">
                  {comparison.team1.name}
                </div>
                <div className="text-5xl font-bold text-primary-600">
                  {comparison.matchup.team1WinProb}%
                </div>
                <div className="text-sm text-neutral-600 mt-2">Win Probability</div>
              </div>

              <div className="text-center text-4xl text-neutral-400">VS</div>

              <div className="text-center">
                <div className="font-display font-bold text-3xl text-neutral-900 mb-2">
                  {comparison.team2.name}
                </div>
                <div className="text-5xl font-bold text-primary-600">
                  {comparison.matchup.team2WinProb}%
                </div>
                <div className="text-sm text-neutral-600 mt-2">Win Probability</div>
              </div>
            </div>

            <div className="relative h-4 bg-neutral-200 rounded-full overflow-hidden">
              <div 
                className="absolute left-0 top-0 h-full bg-primary-600 transition-all"
                style={{ width: `${comparison.matchup.team1WinProb}%` }}
              />
            </div>

            <div className="mt-4 text-center text-neutral-600">
              Predicted Spread: <span className="font-bold">{comparison.matchup.spread > 0 ? '+' : ''}{comparison.matchup.spread}</span>
            </div>
          </div>

          {/* Stats Comparison */}
          <div className="bg-white rounded-2xl shadow-lg p-8">
            <h2 className="text-2xl font-display font-bold text-neutral-900 mb-6">
              Statistical Comparison
            </h2>
            
            <div className="space-y-6">
              <StatComparison
                label="Power Rating"
                team1Value={comparison.team1.rating}
                team2Value={comparison.team2.rating}
                team1Name={comparison.team1.name}
                team2Name={comparison.team2.name}
              />
              <StatComparison
                label="National Rank"
                team1Value={comparison.team1.rank}
                team2Value={comparison.team2.rank}
                team1Name={comparison.team1.name}
                team2Name={comparison.team2.name}
                reverse
              />
              <StatComparison
                label="Offensive Rating"
                team1Value={comparison.team1.stats.offensive_rating}
                team2Value={comparison.team2.stats.offensive_rating}
                team1Name={comparison.team1.name}
                team2Name={comparison.team2.name}
              />
              <StatComparison
                label="Defensive Rating"
                team1Value={comparison.team1.stats.defensive_rating}
                team2Value={comparison.team2.stats.defensive_rating}
                team1Name={comparison.team1.name}
                team2Name={comparison.team2.name}
              />
            </div>
          </div>

          {/* Historical Record */}
          {comparison.historicalRecord.team1Wins + comparison.historicalRecord.team2Wins > 0 && (
            <div className="bg-white rounded-2xl shadow-lg p-8">
              <h2 className="text-2xl font-display font-bold text-neutral-900 mb-6">
                Historical Record
              </h2>
              
              <div className="grid md:grid-cols-3 gap-8 text-center">
                <div>
                  <div className="text-4xl font-bold text-primary-600 mb-2">
                    {comparison.historicalRecord.team1Wins}
                  </div>
                  <div className="text-sm text-neutral-600">{comparison.team1.name} Wins</div>
                </div>

                <div className="flex items-center justify-center text-2xl text-neutral-400">–</div>

                <div>
                  <div className="text-4xl font-bold text-primary-600 mb-2">
                    {comparison.historicalRecord.team2Wins}
                  </div>
                  <div className="text-sm text-neutral-600">{comparison.team2.name} Wins</div>
                </div>
              </div>

              {comparison.historicalRecord.lastMeeting && (
                <div className="mt-6 text-center text-sm text-neutral-600">
                  Last meeting: {comparison.historicalRecord.lastMeeting}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

const StatComparison: React.FC<{
  label: string;
  team1Value: number;
  team2Value: number;
  team1Name: string;
  team2Name: string;
  reverse?: boolean;
}> = ({ label, team1Value, team2Value, team1Name, team2Name, reverse = false }) => {
  const team1Better = reverse ? team1Value < team2Value : team1Value > team2Value;
  const maxValue = Math.max(team1Value, team2Value);
  const team1Percent = (team1Value / maxValue) * 100;
  const team2Percent = (team2Value / maxValue) * 100;

  return (
    <div>
      <div className="text-sm font-medium text-neutral-600 mb-2">{label}</div>
      <div className="grid grid-cols-[1fr_auto_1fr] gap-4 items-center">
        <div className="text-right">
          <span className={`font-mono font-bold text-xl ${team1Better ? 'text-accent-600' : 'text-neutral-900'}`}>
            {team1Value.toFixed(1)}
          </span>
        </div>
        
        <div className="w-px h-8 bg-neutral-200" />
        
        <div className="text-left">
          <span className={`font-mono font-bold text-xl ${!team1Better ? 'text-accent-600' : 'text-neutral-900'}`}>
            {team2Value.toFixed(1)}
          </span>
        </div>
      </div>
      
      <div className="grid grid-cols-2 gap-2 mt-2">
        <div className="h-2 bg-neutral-200 rounded-full overflow-hidden">
          <div 
            className={`h-full transition-all ${team1Better ? 'bg-accent-500' : 'bg-neutral-400'}`}
            style={{ width: `${team1Percent}%` }}
          />
        </div>
        <div className="h-2 bg-neutral-200 rounded-full overflow-hidden">
          <div 
            className={`h-full transition-all ${!team1Better ? 'bg-accent-500' : 'bg-neutral-400'}`}
            style={{ width: `${team2Percent}%` }}
          />
        </div>
      </div>
    </div>
  );
};

export default ComparePage;
