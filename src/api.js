/**
 * @file api.js
 * @description Centralized API module for handling network requests.
 */

/**
 * Submits the contact form data to the backend.
 * @param {FormData} formData - The form data to submit.
 * @returns {Promise<Response>} The fetch response.
 */
export async function submitContactForm(formData) {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    try {
        return await fetch(formData.has('csrf_token') ? '/contact' : './', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: new URLSearchParams(formData).toString(),
            signal: controller.signal,
        });
    } finally {
        clearTimeout(timeout);
    }
}

async function sha256Hex(text) {
    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
    return Array.from(new Uint8Array(digest), byte => byte.toString(16).padStart(2, '0')).join('');
}

/**
 * Solves the contact form's spam puzzle: finds the number the server hid in a
 * SHA-256 hash. Takes about half a second; nothing leaves the browser but the answer.
 * @returns {Promise<string>} The answer, ready to send as the form's `altcha` field.
 */
export async function solveContactChallenge() {
    const response = await fetch('/contact/challenge', { cache: 'no-store', credentials: 'same-origin' });
    if (!response.ok) throw new Error('Challenge unavailable');
    const puzzle = await response.json();
    for (let number = 0; number <= puzzle.maxnumber; number++) {
        if (await sha256Hex(puzzle.salt + number) === puzzle.challenge) {
            return btoa(JSON.stringify({
                algorithm: puzzle.algorithm,
                challenge: puzzle.challenge,
                number,
                salt: puzzle.salt,
                signature: puzzle.signature,
            }));
        }
    }
    throw new Error('Challenge not solved');
}
