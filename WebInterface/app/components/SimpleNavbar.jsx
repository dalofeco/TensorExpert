/*

    Navbar.jsx

    Generic navbar component for navigational usage.

 */

import React from "react";
import PropTypes from "prop-types";

import {Container, Header, Icon, Menu} from "semantic-ui-react";

const SimpleNavbar = ({ title,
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
        <Menu fixed='top' inverted={inverted}>
            <Container id='SimpleNavbar' fluid>


                <Menu.Item as='a' id="SimpleNavbarBackButton" onClick={() => mainAction()}>
                    <Icon name={mainIcon ? mainIcon : 'arrow alternate circle left'}/>
                    {mainCaption ? mainCaption : 'Back'}
                </Menu.Item>

                <Menu.Item as='div' style={{flexGrow: 1}} header>
                    <div style={{margin: "auto"}}>
                        <Header id="SimpleNavbarTitle">
                            {title}
                            <Header as='h5' id="SimpleNavbarSubheader">{subtitle}</Header>
                        </Header>

                    </div>
                </Menu.Item>

                {altComponent ?
                    <altComponent/> :
                    (
                        <Menu.Item id="SimpleNavbarAltButton" as='a' onClick={() => altAction()}>
                            <Icon name={altIcon ? altIcon : 'cogs'}/>
                            {altCaption ? altCaption : 'Useless'}
                        </Menu.Item>
                    )
                }

            </Container>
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
