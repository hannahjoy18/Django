document.addEventListener("DOMContentLoaded", function () {

    document.querySelector(".title")?.addEventListener("click", function () {
        alert("Hi! I'm Hannah. Welcome to my website!");
    });

    document.querySelector("img")?.addEventListener("click", function () {
        alert("You clicked the image!");
    });

    document.getElementById("btn")?.addEventListener("click", function () {
        alert("I love coding and designing websites! Thanks for visiting my personal website.");
    });

});