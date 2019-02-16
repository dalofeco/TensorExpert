import React, {Component} from "react";
import { Container, Dropdown, Grid, Header, Image, Menu, Segment } from "semantic-ui-react";
import PropTypes from "prop-types";
import {connect} from "react-redux";
import {withRouter} from "react-router-dom";

import {ShowSidebarAction} from "../actions/UIActions";
import {LogoutAction} from "../actions/AuthActions";

import AgentStatus from "../containers/AgentStatus";


import '../styles/Navbar.scss';


class Navbar extends Component {

    // Click handler for toggling sidebar
    toggleSidebar(e) {

        // Dispatch action to negate current visibility for sidebar
        this.dispatchSidebar(!this.visible);
    }

    // Render component
    render() {

        const {dispatchLogoutAction} = this.props;

        return (
            <Menu borderless fixed='top' inverted style={{height: '6em'}}>
                <Menu.Item as='a' id="NavbarLogoButton" onClick={this.props.dispatchSidebar}>
                    <Image size='mini' src='/img/logo.png'/>
                </Menu.Item>
                <Grid style={{width: '100%', height:'100%', marginTop: 0}}>
                    <Grid.Row style={{height: '100%'}}>
                        <Grid.Column width={6}/>

                        <Grid.Column width={4} id='FlexCenteredGridColumn'>
                            <Segment basic style={{alignSelf: 'center'}}>
                                <Header id='titleHeader'>
                                    TensorExpert
                                    <Header as='h5' id="NavbarSubheader">by Dalofeco</Header>
                                </Header>
                            </Segment>
                        </Grid.Column>

                        <Grid.Column width={4} id='FlexCenteredGridColumn'>
                            <div style={{alignSelf: 'center'}}>
                                <Menu.Item>
                                    <AgentStatus/>
                                </Menu.Item>
                            </div>
                        </Grid.Column>
                        <Grid.Column width={2} id='FlexCenteredGridColumn'>
                            <div style={{alignSelf: 'center'}}>
                                <Menu.Item id="NavbarAccountButton">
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
                                            <Dropdown.Item onClick={() => dispatchLogoutAction(this.props.history)}>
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
                            </div>
                        </Grid.Column>
                    </Grid.Row>
                </Grid>
            </Menu>
        );
    }
}


// Define required properties
Navbar.propTypes = {
    authenticated: PropTypes.bool.isRequired,
    history: PropTypes.object.isRequired,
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
        dispatchLogoutAction: (history) => dispatch(LogoutAction(history)),
    }
}

export default withRouter(connect(
    mapStateToProps,
    mapDispatchToProps)
(Navbar));
