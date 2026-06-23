import { describe, it, expect, vi } from 'vitest';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import App from './App';

// Mock canvas and other things that framer-motion/ogl might need
vi.mock('./components/AppBackground', () => ({
  default: () => <div data-testid="app-background" />
}));

describe('App Component', () => {
  it('renders without crashing', () => {
    // We only test rendering the app skeleton with router wrapper
    const { container } = render(
      <MemoryRouter>
        <App />
      </MemoryRouter>
    );
    expect(container).toBeTruthy();
  });
});
