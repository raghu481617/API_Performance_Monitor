import React from 'react';

const Card = ({ children, title, className = '' }) => {
  return (
    <div className={`bg-slate-900/60 backdrop-blur-md border border-slate-800/50 rounded-xl p-6 shadow-sm hover:shadow-xl hover:shadow-blue-500/5 transition-all duration-300 ${className}`}>
      {title && (
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-sm font-bold text-slate-400 uppercase tracking-widest">
            {title}
          </h3>
          <div className="w-8 h-1 bg-slate-800/50 rounded-full"></div>
        </div>
      )}
      {children}
    </div>
  );
};

export default Card;
