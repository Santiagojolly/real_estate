import React, { useState, useEffect } from 'react';
import '../pages/DashboardPage.css'; // Leverage existing DashboardPage styles for loading screen layout

interface LoadingScreenProps {
  location: string;
}

export const LoadingScreen: React.FC<LoadingScreenProps> = ({ location }) => {
  const [activeStep, setActiveStep] = useState(0);

  const steps = [
    `Searching property databases for "${location}"...`,
    "De-duplicating gathered listings...",
    "Computing investment scores (Growth, Demand, Risk)...",
    "Analyzing infrastructure projects impact...",
    "Estimating fair pricing & negotiation range...",
    "Generating appreciation forecasts...",
  ];

  useEffect(() => {
    const interval = setInterval(() => {
      setActiveStep((prev) => {
        if (prev < steps.length - 1) {
          return prev + 1;
        }
        return prev;
      });
    }, 2000);

    return () => clearInterval(interval);
  }, [steps.length]);

  return (
    <div className="dash__loading animate-fade">
      <div className="dash__loading-spinner" />
      <h2>AI is analyzing land in {location}...</h2>
      <div className="dash__loading-steps">
        {steps.map((step, idx) => {
          let statusClass = '';
          let prefix = '○ ';

          if (idx < activeStep) {
            statusClass = 'dash__loading-step--done';
            prefix = '✓ ';
          } else if (idx === activeStep) {
            statusClass = 'dash__loading-step--active';
            prefix = '⟳ ';
          }

          return (
            <div key={idx} className={`dash__loading-step ${statusClass}`}>
              {prefix} {step}
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default LoadingScreen;
