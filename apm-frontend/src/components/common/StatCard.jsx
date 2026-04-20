import React from 'react';
import Card from './Card';
import { ArrowUpRight, ArrowDownRight } from 'lucide-react';

const StatCard = ({ label, value, unit, trend, color = 'blue' }) => {
  const colorMap = {
    blue: 'text-blue-500 bg-blue-500/10 border-blue-500/20',
    green: 'text-green-500 bg-green-500/10 border-green-500/20',
    red: 'text-red-500 bg-red-500/10 border-red-500/20',
    amber: 'text-amber-500 bg-amber-500/10 border-amber-500/20',
    indigo: 'text-indigo-500 bg-indigo-500/10 border-indigo-500/20',
  };

  const isPositive = trend && !trend.startsWith('-');

  return (
    <Card className="hover:scale-105 transition-all duration-300 group overflow-hidden relative">
      <div className="flex justify-between items-start relative z-10">
        <div>
          <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-2 group-hover:text-slate-400 transition-colors">{label}</p>
          <div className="flex items-baseline gap-1">
            <h4 className="text-2xl font-black text-white group-hover:text-blue-400 transition-colors">{value}</h4>
            <span className="text-[10px] font-bold text-slate-500 uppercase">{unit}</span>
          </div>
        </div>
        {trend && (
          <div className={`flex items-center gap-0.5 px-2 py-1 rounded-lg text-[10px] font-black border ${isPositive ? 'text-green-400 bg-green-400/10 border-green-400/20' : 'text-red-400 bg-red-400/10 border-red-400/20'}`}>
            {isPositive ? <ArrowUpRight className="w-3 h-3" /> : <ArrowDownRight className="w-3 h-3" />}
            {trend}
          </div>
        )}
      </div>
      
      <div className="mt-5 w-full h-1 bg-slate-800 rounded-full overflow-hidden relative z-10">
        <div 
          className={`h-full rounded-full ${colorMap[color].split(' ')[0].replace('text', 'bg')} transition-all duration-1000 ease-out shadow-[0_0_8px_rgba(59,130,246,0.5)]`}
          style={{ width: '70%' }}
        ></div>
      </div>

      {/* Decorative background glow */}
      <div className={`absolute -right-4 -bottom-4 w-24 h-24 rounded-full blur-3xl opacity-0 group-hover:opacity-20 transition-opacity duration-500 ${colorMap[color].split(' ')[0].replace('text', 'bg')}`}></div>
    </Card>
  );
};

export default StatCard;
