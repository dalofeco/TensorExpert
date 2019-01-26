import React from 'react';
import {
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";
import DatasetCard from "./DatasetCard";

const DatasetCards = () => {

    return (
        <Container style={{marginTop: '6em', paddingLeft: '6em'}}>
            <Grid>
                <Grid.Row>
                    <Grid.Column width='8'>
                        <DatasetCard num='1'/>
                    </Grid.Column>
                    <Grid.Column width='8'>
                        <DatasetCard num='2'/>
                    </Grid.Column>
                </Grid.Row>
                <Grid.Row>
                    <Grid.Column width='8'>
                        <DatasetCard num='3'/>
                    </Grid.Column>
                    <Grid.Column width='8'>
                        <DatasetCard num='4'/>
                    </Grid.Column>
                </Grid.Row>
            </Grid>
        </Container>
    );
};


export default DatasetCards;
