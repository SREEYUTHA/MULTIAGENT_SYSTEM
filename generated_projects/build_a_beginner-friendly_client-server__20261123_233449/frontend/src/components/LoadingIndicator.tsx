import React from 'react';

/**
 * LoadingIndicator component displays a simple spinner and an accessible
 * status message while the application is waiting for a response.
 *
 * The component uses semantic markup and ARIA attributes to ensure
 * screen‑reader users are informed of the loading state.
 */
const LoadingIndicator: React.FC = () => {
  return (
    <div className="loading-indicator" role="status" aria-live="polite">
      <svg
        width="24"
        height="24"
        viewBox="0 0 38 38"
        xmlns="http://www.w3.org/2000/svg"
        stroke="#555"
      >
        <g fill="none" fillRule="evenodd">
          <g transform="translate(1 1)" strokeWidth="2">
            <circle strokeOpacity="0.5" cx="18" cy="18" r="18" />
            <path d="M36 18c0-9.94-8.06-18-18-18">
              <animateTransform
                attributeName="transform"
                type="rotate"
                from="0 18 18"
                to="360 18 18"
                dur="1s"
                repeatCount="indefinite"
              />
            </path>
          </g>
        </g>
      </svg>
      <span className="sr-only">Loading...</span>
    </div>
  );
};

export default LoadingIndicator;