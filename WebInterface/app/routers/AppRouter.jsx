import React, {Component} from "react";
import { getCookie } from "../actions/cookie.js"

import GuestRouter from "./GuestRouter";
import UserRouter from "./UserRouter";
import LoadingPage from "../components/LoadingPage";

class AppRouter extends Component {

    // Initialize inner router state
    state = {
        auth: false,
    };

    // Code runs when component mounts
    componentDidMount = () => {

        // Attempt to authenticate via cookie
        const cookie = getCookie("auth-token");
        console.log(cookie);

        if (cookie)
            // Update ui auth state to true
            this.setState({auth: true});
    };

    // Rendering method called by state change
    render = () => {

        // If authenticated render user router
        if (this.state.auth === true) {
            return <UserRouter />

        // If unauthenticated render guest router
        } else if (this.state.auth === false) {
            return <GuestRouter />
        } else if (this.state.auth === null) {
            return <LoadingPage />
        }
    };
}

// Define required properties for rendering app router
AppRouter.propTypes = {};

export default AppRouter;
