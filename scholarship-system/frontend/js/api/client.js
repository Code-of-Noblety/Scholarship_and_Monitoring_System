// The only file that calls fetch(). Everything else goes through here.

export class ApiError extends Error {
    constructor(message, status = 400) {
        super(message);
        this.status = status;
    }
}

async function request(method, url, body, isForm = false) {
    const options = { method, credentials: "same-origin", headers: {} };

    if (body !== undefined) {
        if (isForm) {
            options.body = body;                       // FormData sets its own type
        } else {
            options.headers["Content-Type"] = "application/json";
            options.body = JSON.stringify(body);
        }
    }

    let response;
    try {
        response = await fetch(url, options);
    } catch {
        throw new ApiError("Cannot reach the server. Is it running?", 0);
    }

    const data = await response.json().catch(() => null);

    if (!response.ok) {
        // A 401 anywhere except the sign-in form means the session ended.
        if (response.status === 401 && !url.endsWith("/auth/login")) {
            document.dispatchEvent(new CustomEvent("app:unauthorized"));
        }
        throw new ApiError(data?.error || "Something went wrong.", response.status);
    }

    return data;
}

export const api = {
    get: url => request("GET", url),
    post: (url, body = {}) => request("POST", url, body),
    put: (url, body) => request("PUT", url, body),
    patch: (url, body) => request("PATCH", url, body),
    upload: (url, formData) => request("POST", url, formData, true),
};
