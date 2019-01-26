
// Define initial states for all stores

export const UIState = () => {
    return {
        "sidebar": false,
    }
};


export const AuthState = () => {
    return {
        "authenticated": false,
        "username": "",
        "password": "",
        "authToken": "",
    }
};

export const DatasetState = () => {
    return {
        "details": {},
    }
};

export const RouteState = () => {
    return {
        "location": "/",
        "authenticated": false,
    }
}
