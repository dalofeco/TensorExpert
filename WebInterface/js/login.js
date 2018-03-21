/* LOGIN.js by Dalofeco

    Provides login form delivery functionality for login process

*/


$(document).ready(function() {
    
    // Set click listener for login button
    $("#login-button").on('click', function() {
        
        // Define form data
        var formData = { 
            username: $("#username-input")[0].value,
            password: $("#password-input")[0].value
        }
        
        // JSON stringify for sending
        formData = JSON.stringify(formData)
        
        // Send AJAX POST request for login
        $.ajax({
            type: "POST",
            url: "/login",
            data: formData,
            dataType: "json",
            contentType: "application/json",
            success: responseHandler
        });
    });
});

function responseHandler(result) {
    
    if (result.hasOwnProperty('redirect_url')) {

        // Redirect user to defined url
        window.location.replace(result['redirect_url'])

    } else if (result.hasOwnProperty('message')) {

        // Get message and display to user
        message = result['message']
        $("#login-modal-body-text").text(message)

        // Trigger the message modal to show to user
        $("#login-message-modal").modal()
    }
}