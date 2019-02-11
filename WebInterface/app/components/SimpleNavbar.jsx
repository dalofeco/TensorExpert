/*

    Navbar.jsx

    Generic navbar component for navigational usage.

 */

import React from "react";
import PropTypes from "prop-types";

import {Button, Container, Header, Icon, Menu} from "semantic-ui-react";

const SimpleNavbar = ({
                          title,
                          mainAction,
                          mainCaption = null,
                          mainIcon = null,
                          altAction,
                          altCaption,
                          altIcon = null,
                          altComponent = null,
                          subtitle = null,
                          inverted = true,
                      }) => {

    return (
        <Menu borderless fixed='top' inverted={inverted}>
            <div id='SimpleNavbar' style={{display: 'flex', justifyContent: 'space-between', width: '100%'}}>

                <div style={{alignSelf: 'center'}}>
                    <Menu.Item id="SimpleNavbarBackButton" onClick={() => mainAction()}>
                        <Icon name={mainIcon ? mainIcon : 'arrow alternate circle left'}/>
                        {mainCaption ? mainCaption : 'Back'}
                    </Menu.Item>
                </div>

                <div style={{alignSelf: 'center'}}>
                    <Menu.Item as='div' header>
                        <div style={{margin: "auto"}}>
                            <Header id="SimpleNavbarTitle">
                                {title}
                                <Header as='h5' id="SimpleNavbarSubheader">{subtitle}</Header>
                            </Header>

                        </div>
                    </Menu.Item>
                </div>

                <div style={{alignSelf: 'center'}}>
                    {altComponent ?
                        <altComponent/> :
                        (
                            <Menu.Item id="SimpleNavbarAltButton" onClick={() => altAction()}>
                                <Icon name={altIcon ? altIcon : 'cogs'}/>
                                {altCaption ? altCaption : 'Useless'}
                            </Menu.Item>
                        )
                    }
                </div>

            </div>
        </Menu>
    );
};

SimpleNavbar.propTypes = {
    inverted: PropTypes.bool,
    title: PropTypes.string.isRequired,
    subtitle: PropTypes.string,
    mainAction: PropTypes.func.isRequired,
    altAction: PropTypes.func.isRequired,
    altComponent: PropTypes.object,
};

export default SimpleNavbar;
