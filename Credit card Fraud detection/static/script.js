// FraudShield AI Real-Time Effects


document.addEventListener(
"DOMContentLoaded",
function(){



// LIVE SYSTEM CLOCK

let clock=document.createElement("div");

clock.style.position="fixed";
clock.style.bottom="20px";
clock.style.right="20px";
clock.style.background="rgba(255,255,255,0.1)";
clock.style.padding="10px 20px";
clock.style.borderRadius="20px";
clock.style.color="#38bdf8";


document.body.appendChild(clock);



function updateClock(){


let now=new Date();


clock.innerHTML=
"🕒 "+now.toLocaleTimeString();


}



setInterval(updateClock,1000);

updateClock();







// BUTTON ANALYSIS EFFECT


let button=document.querySelector(
"button"
);



if(button){


button.addEventListener(
"click",
function(){


button.innerHTML=
"🔄 ANALYZING...";


});


}







// AUTO SECURITY MESSAGE


let messages=[

"Scanning transaction patterns...",

"Analyzing user behaviour...",

"Checking fraud indicators...",

"Running ML prediction..."

];



let index=0;



setInterval(
function(){


let text=document.querySelector(
".top-status p"
);



if(text){


text.innerHTML=
messages[index];


index=(index+1)%messages.length;


}



},
3000
);



});