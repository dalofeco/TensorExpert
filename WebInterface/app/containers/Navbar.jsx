import React, {Component} from "react";
import {Container, Dropdown, Grid, Header, Image, Menu, Segment} from "semantic-ui-react";
import PropTypes from "prop-types";
import {connect} from "react-redux";

import {RouterNavigateAction} from "../actions/RouterActions";
import {ShowSidebarAction} from "../actions/UIActions";
import {LogoutAction} from "../actions/AuthActions";

import '../styles/Navbar.scss';


class Navbar extends Component {

    // Click handler for toggling sidebar
    toggleSidebar(e) {

        // Dispatch action to negate current visibility for sidebar
        this.dispatchSidebar(!this.visible);
    }

    // Render component
    render() {

        const { dispatchLogoutAction } = this.props;

        return (
            <Menu fixed='top' inverted>
                <Container id='Navbar' fluid>

                    <Menu.Item as='a' id="NavbarLogoButton" onClick={this.props.dispatchSidebar}>
                        <Image size='mini' src='/img/logo.png'/>
                    </Menu.Item>

                    <Menu.Item as='div' style={{flexGrow: 1}} header>
                        <div style={{margin: "auto"}}>

                            <Header id='titleHeader'>
                                CryptoExpert
                                <Header as='h5' id="NavbarSubheader">by Dalofeco</Header>
                            </Header>

                        </div>
                    </Menu.Item>

                    <Menu.Item id="NavbarAccountButton" as='a'>
                        <Dropdown fluid item simple text='My Account'>
                            <Dropdown.Menu id="NavbarAccountDropdown">


                                <Dropdown.Divider/>
                                <Dropdown.Header>
                                    <span className="text">Account Settings</span>
                                </Dropdown.Header>

                                <Dropdown.Item>
                                    <i className='user icon'/>
                                    <span className='text'>My Account</span>
                                </Dropdown.Item>
                                <Dropdown.Item onClick={() => dispatchLogoutAction()}>
                                    <i className='lock icon'/>
                                    <span className='text'>Logout</span>
                                </Dropdown.Item>

                                <Dropdown.Header>
                                    <span className="text">App Settings</span>
                                </Dropdown.Header>

                                <Dropdown.Item>
                                    <i className='cog icon'/>
                                    <span className="text">Settings</span>
                                </Dropdown.Item>
                                <Dropdown.Item>
                                    <i className='question icon'/>
                                    <span className="text">Help</span>
                                </Dropdown.Item>
                            </Dropdown.Menu>
                        </Dropdown>
                    </Menu.Item>
                </Container>
            </Menu>

        )
    }
}


// Define required properties
Navbar.propTypes = {
    authenticated: PropTypes.bool.isRequired,
};


// Maps the state to properties
const mapStateToProps = state => {
    return {
        "authenticated": state.auth.authenticated,
        "sidebarVisible": state.ui.sidebar.visible,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = dispatch => {
    return {
        dispatchSidebar: () => dispatch(ShowSidebarAction(null)),
        dispatchRouter: (location) => dispatch(RouterNavigateAction(location)),
        dispatchLogoutAction: () => dispatch(LogoutAction()),
    }
}

export default connect(
    mapStateToProps,
    mapDispatchToProps)
(Navbar);
