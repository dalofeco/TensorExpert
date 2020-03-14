import React from "react";
import ReactDOM from "react-dom";
import ReactTestUtils from "react-dom/test-utils";
import App from "../app/containers/App";

jest.mock('@material-ui/core/Button');

test('<Content> displays...', () => {
  const app = ReactTestUtils.renderIntoDocument(
    <App
      title="Title" 
      subtitle="Subtitle" 
      text="Text" 
    />
  );
  const appNode = ReactDOM.findDOMNode(app);
  expect(appNode.textContent).toEqual("TitleSubtitleText");
});
