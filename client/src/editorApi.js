export async function editorFetch(url, options) {
    const token = window.prompt('Enter the editor API token');
    if (token === null) {
        return null;
    }

    const response = await fetch(url, {
        ...options,
        headers: {
            ...options.headers,
            Authorization: `Bearer ${token}`,
        },
    });

    if (!response.ok) {
        throw new Error(`Editor request failed with status ${response.status}`);
    }

    return response;
}
