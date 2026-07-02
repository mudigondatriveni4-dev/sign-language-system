function startCamera() {

const video = document.getElementById('camera');

navigator.mediaDevices.getUserMedia({ video: true })
    .then(function(stream) {
        video.srcObject = stream;
    })
    .catch(function(error) {
        alert("Camera access denied");
    });


setInterval(getGesture, 2000);

}

function getGesture() {

fetch('/predict')
    .then(function(response) {
        return response.json();
    })
    .then(function(data) {
        document.getElementById("outputText").innerText = data.gesture;
    })
    .catch(function(error) {
        console.log("Error:", error);
    });

}