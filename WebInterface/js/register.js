/* REGISTER.js by Dalofeco

    Provides form delivery functionality for registration process

*/

$(document).ready(function() {
    
    // Set handler for register button click action
    $("#register-button").on("click", function() {
        
        // Make sure confirmation password is equal to password
        if ($("#password-input")[0].value == $("#password-confirm-input")[0].value) {

            // Get form data and JSON stringify
            var formData = {
                username: $("#username-input")[0].value,
                name: $("#name-input")[0].value,
                lastName: $("#lastname-input")[0].value,
                email: $("#email-input")[0].value,
                password: $("#password-input")[0].value,
                walletName: "TheOGWallet"
            }
            
            // Iterate through keys to make sure all are filled
            for (var key in formData) {
                
                // Make sure it is a formData exlusive property
                if (formData.hasOwnProperty(key)) {
                    
                    if (formData["key"] == "") {
                        window.alert("You have to fill every field!")
                        return
                    } 
                }
                
            }
            
            // Stringify the data for sending
            formData = JSON.stringify(formData)
            
            // Create ajax post request to send form data
            $.ajax({
                type: "POST",
                url: "/register",
                data: formData,
                dataType: "json",
                contentType: "application/json",
                success: responseHandler
            });
            
            
        // Password does not match the confirmation
        } else {
            window.alert("Password does not match the confirmation password. Please check and retry!")
        }
    });               
});

function responseHandler(result) {
    
    if (result.hasOwnProperty('redirect_url')) {

        // Redirect user to defined url
        window.location.replace(result['redirect_url'])

    } else if (result.hasOwnProperty('message')) {

        // Get message and display to user
        message = result['message']
        $("#register-modal-body-text").text(message)

        // Trigger the message modal to show to user
        $("#register-message-modal").modal()
    }
}