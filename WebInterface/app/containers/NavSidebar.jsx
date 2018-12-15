import React, { Component } from 'react';
import { connect } from 'react-redux';
import { Link } from 'react-router-dom';
import PropTypes from 'prop-types';
import { Sidebar, Segment, Button, Menu, Icon, Image, Header } from 'semantic-ui-react'

import { ShowSidebarAction } from '../actions/UIActions';

import '../styles/NavSidebar.scss'
import {RouterNavigateAction} from "../actions/RouterActions";

/*
 * Define SidebarContainer class container
 */
class NavSidebar extends Component {

    render = () => {
        return (
                <Sidebar
                    as={Menu}
                    animation='overlay'
                    icon='labeled'
                    inverted
                    vertical
                    visible={this.props.visible}
                    id="SidebarComponent"
                >

                    <Menu.Item style={{height:'6.05em'}}/>

                    <Menu.Item as={Link} to='/dashboard'>
                        <Icon name='th'/>
                    </Menu.Item>

                    <Menu.Item as={Link} to='/'>
                        <Icon name='tachometer alternate'/>
                    </Menu.Item>

                    <Menu.Item as={Link} to='/datasets'>
                        <Icon name='hdd outline'/>
                    </Menu.Item>

                    <Menu.Item as={Link} to='/models'>
                        <Icon name='microchip'/>
                    </Menu.Item>

                    <Menu.Item as='a' onClick={(e) => this.props.dispatchShowSidebar(false)}>
                        <Icon name='home'/>
                    </Menu.Item>
                </Sidebar>



        );
    }
}

// Define required properties
NavSidebar.propTypes = {
    visible: PropTypes.bool.isRequired,
};


// Maps the AuthPage's state to properties
const mapStateToProps = state => {
    return {
        "visible": state.ui.sidebar.visible, // && state.auth.authenticated,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = dispatch => {
    return {
        dispatchShowSidebar: (visible) => dispatch(ShowSidebarAction(visible)),
        dispatchRouter: (location) => dispatch(RouterNavigateAction(location)),
    }
};

export default connect(
    mapStateToProps,
    mapDispatchToProps)
(NavSidebar);
