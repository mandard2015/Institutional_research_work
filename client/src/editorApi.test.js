import { afterEach, describe, expect, it, vi } from 'vitest';
import { editorFetch } from './editorApi';

describe('editorFetch', () => {
    afterEach(() => {
        vi.restoreAllMocks();
        vi.unstubAllGlobals();
        sessionStorage.clear();
    });

    it('sends the prompted token as a bearer header without storing it', async () => {
        vi.spyOn(window, 'prompt').mockReturnValue('temporary-editor-token');
        const fetchMock = vi.fn().mockResolvedValue({ ok: true });
        vi.stubGlobal('fetch', fetchMock);

        await editorFetch('/add', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
        });

        expect(fetchMock).toHaveBeenCalledWith('/add', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                Authorization: 'Bearer temporary-editor-token',
            },
        });
        expect(sessionStorage.length).toBe(0);
    });

    it('does not send a request when the editor cancels the prompt', async () => {
        vi.spyOn(window, 'prompt').mockReturnValue(null);
        const fetchMock = vi.fn();
        vi.stubGlobal('fetch', fetchMock);

        await expect(editorFetch('/delete', { method: 'POST' })).resolves.toBeNull();
        expect(fetchMock).not.toHaveBeenCalled();
    });

    it('reports unsuccessful server responses', async () => {
        vi.spyOn(window, 'prompt').mockReturnValue('temporary-editor-token');
        vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: false, status: 401 }));

        await expect(editorFetch('/edit', { method: 'POST' }))
            .rejects.toThrow('Editor request failed with status 401');
    });
});
