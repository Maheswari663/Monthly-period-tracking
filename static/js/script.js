// static/js/script.js

// ===== Tabs =====
function openTab(evt, tabName){
  const contents = document.querySelectorAll('.tab-content');
  const btns = document.querySelectorAll('.tab-btn');
  contents.forEach(c => c.style.display='none');
  btns.forEach(b => b.classList.remove('active'));
  document.getElementById(tabName).style.display='block';
  evt.currentTarget.classList.add('active');
}

// ===== Mood & Flow Charts =====
const moodCounts = JSON.parse(document.getElementById('moodData').textContent);
const moodCtx = document.getElementById('moodcharts').getContext('2d');
new Chart(moodCtx,{
  type:'bar',
  data:{labels:Object.keys(moodCounts), datasets:[{label:'Mood Entries', data:Object.values(moodCounts), backgroundColor:['#FF6384','#36A2EB','#FFCE56']}]},
  options:{responsive:true, plugins:{legend:{display:false}, title:{display:true,text:'Mood Tracker'}}, scales:{y:{beginAtZero:true,precision:0}}}
});

const flowCounts = JSON.parse(document.getElementById('flowData').textContent);
const flowCtx = document.getElementById('flowcharts').getContext('2d');
new Chart(flowCtx,{
  type:'bar',
  data:{labels:Object.keys(flowCounts), datasets:[{label:'Flow Entries', data:Object.values(flowCounts), backgroundColor:['#4BC0C0','#FF9F40','#9966FF']}]},
  options:{responsive:true, plugins:{legend:{display:false}, title:{display:true,text:'Flow Tracker'}}, scales:{y:{beginAtZero:true,precision:0}}}
});

// ===== Calendar =====
const calendarDiv = document.getElementById('calendarDiv');
const periods = JSON.parse(document.getElementById('periodsData').textContent);
const periodDays = [];
periods.forEach(p=>{
  let start=new Date(p.start_date), end=new Date(p.end_date);
  for(let d=new Date(start); d<=end; d.setDate(d.getDate()+1))
    periodDays.push(new Date(d).toDateString());
});

let month=(new Date()).getMonth();
let year=(new Date()).getFullYear();

function generateCalendar(m,y){
  const firstDay=new Date(y,m,1).getDay();
  const lastDate=new Date(y,m+1,0).getDate();
  let table='<table style="width:100%; text-align:center; border-collapse: collapse;">';
  table+='<tr><th colspan="7">'+new Date(y,m).toLocaleString('default',{month:'long'})+' '+y+'</th></tr>';
  table+='<tr><th>Sun</th><th>Mon</th><th>Tue</th><th>Wed</th><th>Thu</th><th>Fri</th><th>Sat</th></tr><tr>';
  for(let i=0;i<firstDay;i++) table+='<td></td>';
  for(let d=1;d<=lastDate;d++){
    let dateStr=new Date(y,m,d).toDateString();
    let color=periodDays.includes(dateStr)?'#FFB6C1':'#fff';
    table+=`<td style="padding:8px;border:1px solid #ddd;background:${color}">${d}</td>`;
    if((d+firstDay)%7===0) table+='</tr><tr>';
  }
  table+='</tr></table>';
  calendarDiv.innerHTML=table;
}
function prevMonth(){month--; if(month<0){month=11;year--;} generateCalendar(month,year);}
function nextMonth(){month++; if(month>11){month=0;year++;} generateCalendar(month,year);}
generateCalendar(month,year);

// ===== Daily Tips Carousel =====
const tips=[
  {text:"Take 10 mins for deep breathing 🧘‍♀️", image:"yoga1.jpg"},
  {text:"Drink 8 glasses of water 💧", image:"water.jpg"},
  {text:"Stretch before bed 😴", image:"stretch.jpg"},
  {text:"Eat iron-rich foods 🥬", image:"spinach.jpg"},
  {text:"Cat-Cow yoga relieves cramps 🐱🐮", image:"catcow.jpg"}
];
let tipIndex=0;
function updateTip(){
  document.getElementById('tipImage').src=`/static/images/${tips[tipIndex].image}`;
  document.getElementById('tipText').textContent=tips[tipIndex].text;
}
function prevTip(){tipIndex=(tipIndex-1+tips.length)%tips.length; updateTip();}
function nextTip(){tipIndex=(tipIndex+1)%tips.length; updateTip();}
window.onload=updateTip;

// ===== Optional Swipe Support for mobile =====
let touchstartX=0, touchendX=0;
const slide=document.querySelector('.tip-slide');
slide.addEventListener('touchstart', e => {touchstartX=e.changedTouches[0].screenX;});
slide.addEventListener('touchend', e => {
  touchendX=e.changedTouches[0].screenX;
  if(touchendX<touchstartX-50) nextTip();
  if(touchendX>touchstartX+50) prevTip();
});

