import React, {Component} from "react";
import {connect} from "react-redux";
import {Button, Card, Container, Dimmer, Grid, Header, Icon, Image, Loader, Segment, Menu} from "semantic-ui-react";
import PropTypes from "prop-types";

import {DisplayErrorAction} from "../actions/UIActions";
import {FetchStatusAction} from "../actions/AgentActions";


import '../styles/AgentStatus.scss';

class AgentStatus extends Component {

    mapName = (name) => {

        const agentMap = {
            GDAX: 'GDAX',
            BINANCE: 'Binance',
            COINDESK: 'Coindesk',
            CCN: 'CCN',
            COINTELEGRAPH: 'Cointelegraph',
            BTCWIRES: 'BTCWIRES',
        };

        if (name in agentMap) return agentMap[name];
        else return name;

    };

    componentDidMount() {
        const {dispatchFetchStatus} = this.props;
        dispatchFetchStatus();
    };

    refreshStatus = () => {
        const {dispatchFetchStatus, dispatchErrorMessage} = this.props;
        dispatchFetchStatus().catch((err) => dispatchErrorMessage(err))
    };


    render = () => {


        const {status, loading} = this.props;

        let cards = [];
        let count = 0;
        for (let name in status) {
            if (status.hasOwnProperty(name)) {
                const icon = status[name].active ? (<Icon color="green" name="circle check"/>) : (
                    <Icon name="exclamation circle"/>);
                count++;
                cards.push(
                    <span style={{marginRight: '1em'}}>
                        {icon}{this.mapName(name)}
                    </span>
                ) // {/*<span className='date'>{status[name].status}</span>*/}

                if (count % 3 === 0) cards.push(<br/>, <br/>)
            }
        }

        cards.pop()
        cards.pop()

        if (loading) return (
            <Segment inverted basic>
                <Loader active size='small'>
                    Connecting to agents...
                </Loader>
            </Segment>
        );

        else return (
            <Segment inverted basic style={{textAlign: 'center'}}>
                {cards}
            </Segment>
        );
    };
}

AgentStatus.propTypes = {
    status: PropTypes.objectOf(
        PropTypes.shape({
            status: PropTypes.string.isRequired,
            active: PropTypes.bool.isRequired,
        })
    ).isRequired,
};

// Maps the AgentStatus's state to properties
const mapStateToProps = state => {
    return {
        status: state.agents.status,
        loading: state.agents.loading,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = {
    dispatchFetchStatus: FetchStatusAction,
    dispatchErrorMessage: DisplayErrorAction,
};


export default connect(
    mapStateToProps,
    mapDispatchToProps
)(AgentStatus);
