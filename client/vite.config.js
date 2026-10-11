import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

export default defineConfig({
    plugins: [react()],
    server: {
        proxy: {
            '/api': 'http://127.0.0.1:5000',
            '/add': 'http://127.0.0.1:5000',
            '/edit': 'http://127.0.0.1:5000',
            '/delete': 'http://127.0.0.1:5000',
        },
    },
    test: {
        environment: 'jsdom',
        globals: true,
        setupFiles: './src/setupTests.js',
        clearMocks: true,
    },
});
