from flask import Flask, render_template_string, url_for

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<style>
body{
    margin:0;
    font-family:Segoe UI;
    background:#1a1a1a;
    color:white;
    overflow:hidden;
    display:flex;
    flex-direction:column;
}

.player-area{
    flex:1;
    display:flex;
    flex-direction:column;
    align-items:center;
    justify-content:center;
    padding:8px;
}

#p2{
    transform:rotate(180deg);
    background:#2c3e50;
}

#p1{
    background:#34495e;
}

.q-text{
    font-size:1rem;
    font-weight:bold;
    text-align:center;
    padding:8px;
    max-width:95%;
}

.entry{
    background:white;
    color:black;
    width:180px;
    height:40px;
    font-size:1.2rem;
    text-align:center;
    margin-bottom:10px;
    border-radius:5px;
    line-height:40px;
}

.dial-pad{
    display:grid;
    grid-template-columns:repeat(4,1fr);
    gap:6px;
    width:95%;
    max-width:280px;
}

button{
    padding:10px;
    font-size:0.9rem;
    border:none;
    border-radius:8px;
    font-weight:bold;
    cursor:pointer;
    transition:0.2s;
}

button:hover{
    transform:scale(1.05);
}

.start-btn{
    background:#3498db;
    color:white;
}

.easy-btn{
    background:#2ecc71;
    color:white;
}

.medium-btn{
    background:#f39c12;
    color:white;
}

.hard-btn{
    background:#e74c3c;
    color:white;
}

.submit-btn{
    grid-column:span 4;
    background:#27ae60;
    color:white;
}

.score-box{
    font-size:1rem;
    margin-bottom:5px;
    color:#f1c40f;
}

#overlay,#nameScreen,#rulesScreen{
    position:fixed;
    top:0;
    left:0;
    width:100%;
    height:100%;
    background:rgba(0,0,0,0.95);
    color:white;
    display:flex;
    flex-direction:column;
    justify-content:center;
    align-items:center;
    z-index:100;
}

#overlay,#rulesScreen{
    display:none;
}

.flash{
    animation:flash 0.5s;
}

@keyframes flash{
    0%{background:#2ecc71;}
    50%{background:#f1c40f;}
    100%{background:white;}
}
</style>
</head>
<body>

<div id="nameScreen">
<h2>Enter Player Names</h2>

<input id="p1name" placeholder="Player 1 Name"><br><br>
<input id="p2name" placeholder="Player 2 Name"><br><br>

<h3>Select Difficulty</h3>

<div style="display:flex;gap:10px;">
<button class="easy-btn" onclick="setDifficulty('easy')">Easy</button>
<button class="medium-btn" onclick="setDifficulty('medium')">Medium</button>
<button class="hard-btn" onclick="setDifficulty('hard')">Hard</button>
</div>

<br>
<div id="difficultyText">Selected: EASY</div>
<br>

<button class="start-btn" onclick="showRules()">START GAME</button>
</div>

<div id="rulesScreen">
<h2>Game Rules</h2>
<ul>
<li>Each correct answer gives 2 marks</li>
<li>Wrong answer freezes your pad for 3 seconds</li>
<li>50 questions only</li>
<li>Highest score wins</li>
</ul>
<button class="start-btn" onclick="startGameFromRules()">Start Game</button>
</div>

<div id="overlay">
<h1 id="winner-text"></h1>
<p id="final-scores"></p>
<button class="start-btn" onclick="location.reload()">RESTART</button>
</div>

<audio id="correctSound" src="{{ url_for('static', filename='correct.mp3') }}"></audio>
<audio id="wrongSound" src="{{ url_for('static', filename='wrong.mp3') }}"></audio>
<audio id="winSound" src="{{ url_for('static', filename='win.mp3') }}"></audio>
<audio id="bgSound" src="{{ url_for('static', filename='background.mp3') }}" loop></audio>

<!-- PLAYER 2 -->
<div id="p2" class="player-area">
<div class="score-box" id="score2">Player 2: 0</div>
<div id="display2" class="entry"></div>

<div class="dial-pad" id="pad2">
<button onclick="addNum(2,'1')">1</button>
<button onclick="addNum(2,'2')">2</button>
<button onclick="addNum(2,'3')">3</button>
<button onclick="addNum(2,'4')">4</button>
<button onclick="addNum(2,'5')">5</button>
<button onclick="addNum(2,'6')">6</button>
<button onclick="addNum(2,'7')">7</button>
<button onclick="addNum(2,'8')">8</button>
<button onclick="addNum(2,'9')">9</button>
<button onclick="addNum(2,'.')">.</button>
<button onclick="addNum(2,'0')">0</button>
<button onclick="setDirection(2,'up')">UP</button>
<button onclick="setDirection(2,'down')">DOWN</button>
<button onclick="clearN(2)">CLEAR</button>
<button class="submit-btn" onclick="check(2)">SUBMIT</button>
</div>
</div>

<!-- QUESTION AREA -->
<div style="display:flex;flex-direction:column;height:170px;">

<div style="flex:1;display:flex;flex-direction:column;justify-content:center;align-items:center;transform:rotate(180deg);background:#34495e;">
<div id="round-top">Round 1 / 50</div>
<div class="q-text" id="q-top"></div>
</div>

<div style="height:4px;background:white;"></div>

<div style="flex:1;display:flex;flex-direction:column;justify-content:center;align-items:center;background:#2ecc71;">
<div id="round-bottom">Round 1 / 50</div>
<div class="q-text" id="q-bottom"></div>
</div>

</div>

<!-- PLAYER 1 -->
<div id="p1" class="player-area">
<div id="display1" class="entry"></div>
<div class="score-box" id="score1">Player 1: 0</div>

<div class="dial-pad" id="pad1">
<button onclick="addNum(1,'1')">1</button>
<button onclick="addNum(1,'2')">2</button>
<button onclick="addNum(1,'3')">3</button>
<button onclick="addNum(1,'4')">4</button>
<button onclick="addNum(1,'5')">5</button>
<button onclick="addNum(1,'6')">6</button>
<button onclick="addNum(1,'7')">7</button>
<button onclick="addNum(1,'8')">8</button>
<button onclick="addNum(1,'9')">9</button>
<button onclick="addNum(1,'.')">.</button>
<button onclick="addNum(1,'0')">0</button>
<button onclick="setDirection(1,'up')">UP</button>
<button onclick="setDirection(1,'down')">DOWN</button>
<button onclick="clearN(1)">CLEAR</button>
<button class="submit-btn" onclick="check(1)">SUBMIT</button>
</div>
</div>

<script>
let ans=0;
let round=1;
const totalRounds=50;
let scores={1:0,2:0};
let inputs={1:"",2:""};
let playerNames={1:"Player 1",2:"Player 2"};
let difficulty="easy";

function setDifficulty(level){
    difficulty=level;
    document.getElementById("difficultyText").innerText =
    "Selected: " + level.toUpperCase();
}

function showRules(){
    playerNames[1]=document.getElementById("p1name").value || "Player 1";
    playerNames[2]=document.getElementById("p2name").value || "Player 2";
    document.getElementById("nameScreen").style.display="none";
    document.getElementById("rulesScreen").style.display="flex";
}

function startGameFromRules(){
    document.getElementById("rulesScreen").style.display="none";
    startGame();
}

function startGame(){
    updateScores();
    document.getElementById("bgSound").play().catch(()=>{});
    nextQ();
}

function updateScores(){
    document.getElementById("score1").innerText=playerNames[1]+": "+scores[1];
    document.getElementById("score2").innerText=playerNames[2]+": "+scores[2];
}

function formatNumber(num){
    return Number(num).toLocaleString();
}

function roundTo(value, decimals){
    return Number(Math.round(value+'e'+decimals)+'e-'+decimals);
}

function significantFigures(num, sf){
    return Number.parseFloat(Number(num).toPrecision(sf));
}

function generateQuestion(){
    let type=Math.floor(Math.random()*5);
    let max=9999;

    if(difficulty==="medium") max=999999;
    if(difficulty==="hard") max=999999999;

    if(type===0){
        let num=Math.floor(Math.random()*max)+1;
        let places=[];

        if(difficulty==="easy"){
            places=[
                {value:10,name:"nearest ten"},
                {value:100,name:"nearest hundred"},
                {value:1000,name:"nearest thousand"}
            ];
        }

        if(difficulty==="medium"){
            places=[
                {value:10,name:"nearest ten"},
                {value:100,name:"nearest hundred"},
                {value:1000,name:"nearest thousand"},
                {value:10000,name:"nearest ten thousand"},
                {value:100000,name:"nearest hundred thousand"}
            ];
        }

        if(difficulty==="hard"){
            places=[
                {value:10,name:"nearest ten"},
                {value:100,name:"nearest hundred"},
                {value:1000,name:"nearest thousand"},
                {value:10000,name:"nearest ten thousand"},
                {value:100000,name:"nearest hundred thousand"},
                {value:1000000,name:"nearest million"}
            ];
        }

        let place=places[Math.floor(Math.random()*places.length)];
        ans=Math.round(num/place.value)*place.value;

        return "Round off " + formatNumber(num) +
        " to the " + place.name;
    }

    if(type===1){
        let num=(Math.random()*100).toFixed(5);
        let dp=Math.floor(Math.random()*3)+1;

        ans=roundTo(num,dp);

        return "Round off " + num +
        " to " + dp + " decimal places";
    }

    if(type===2){
        let num=Math.floor(Math.random()*max)+1;
        let sf=Math.floor(Math.random()*3)+1;

        ans=significantFigures(num,sf);

        return "Round off " + formatNumber(num) +
        " to " + sf + " significant figures";
    }

    if(type===3){
        let num=(Math.random()*100).toFixed(4);

        let places=[
            {dp:1,name:"nearest tenth"},
            {dp:2,name:"nearest hundredth"},
            {dp:3,name:"nearest thousandth"}
        ];

        let place=places[Math.floor(Math.random()*places.length)];

        ans=roundTo(num,place.dp);

        return "Round off " + num +
        " to the " + place.name;
    }

    if(type===4){
        let num=Math.floor(Math.random()*900)+100;
        let rounded=Math.round(num/10)*10;

        ans=(rounded>num) ? "up" : "down";

        return "Does " + formatNumber(num) +
        " round UP or DOWN to the nearest ten?";
    }
}

function nextQ(){
    if(round>totalRounds){
        showEnd();
        return;
    }

    let q=generateQuestion();

    document.getElementById("round-top").innerText =
    "Round " + round + " / " + totalRounds;

    document.getElementById("round-bottom").innerText =
    "Round " + round + " / " + totalRounds;

    document.getElementById("q-top").innerText=q;
    document.getElementById("q-bottom").innerText=q;

    clearN(1);
    clearN(2);
}

function addNum(player,num){
    if(inputs[player].length<20){
        if(num==="." && inputs[player].includes(".")) return;
        inputs[player]+=num;
        document.getElementById("display"+player).innerText=inputs[player];
    }
}

function setDirection(player,direction){
    inputs[player]=direction;
    document.getElementById("display"+player).innerText=direction.toUpperCase();
}

function clearN(player){
    inputs[player]="";
    document.getElementById("display"+player).innerText="";
}

function freezePad(player){
    const pad=document.getElementById("pad"+player);

    pad.querySelectorAll("button").forEach(btn=>{
        btn.disabled=true;
    });

    setTimeout(()=>{
        pad.querySelectorAll("button").forEach(btn=>{
            btn.disabled=false;
        });
    },3000);
}

function check(player){
    if(
        String(inputs[player]).toLowerCase()===String(ans).toLowerCase()
        || Number(inputs[player])===Number(ans)
    ){
        document.getElementById("correctSound").play();

        document.getElementById("display"+player).classList.add("flash");

        setTimeout(()=>{
            document.getElementById("display"+player).classList.remove("flash");
        },500);

        scores[player]+=2;
        round++;
        updateScores();
        nextQ();

    }else{
        document.getElementById("wrongSound").play();
        clearN(player);
        freezePad(player);
    }
}

function showEnd(){
    document.getElementById("winSound").play();
    document.getElementById("overlay").style.display="flex";

    let winner="Draw!";

    if(scores[1]>scores[2]){
        winner=playerNames[1]+" Wins!";
    }else if(scores[2]>scores[1]){
        winner=playerNames[2]+" Wins!";
    }

    document.getElementById("winner-text").innerText=winner;
    document.getElementById("final-scores").innerText=
    playerNames[1]+": "+scores[1]+" | "+playerNames[2]+": "+scores[2];
}
</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_TEMPLATE)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)