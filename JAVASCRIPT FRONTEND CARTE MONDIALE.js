// HTML: <div id="map" style="width:100%; height:600px;"></div>
import L from "leaflet";

const map = L.map('map').setView([20,0],2);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'&copy; OSM'}).addTo(map);
const markers={};
const ws=new WebSocket("ws://localhost:6789");

ws.onmessage=function(event){
    const logs=JSON.parse(event.data);
    logs.forEach(l=>{
        const key=l.user_id+"_"+l.ip;
        if(!markers[key]){
            const marker=L.circleMarker([getLat(l.city),getLng(l.city)],{radius:8,color:'red'}).addTo(map);
            marker.bindPopup(`${l.user_id}|${l.ip}|${l.country}|${l.action}`);
            markers[key]=marker;
        }else{markers[key].setLatLng([getLat(l.city),getLng(l.city)])}
    });
};

function getLat(city){return Math.random()*140-70;}
function getLng(city){return Math.random()*360-180;}
function animateAttack(source,target){const poly=L.polyline([source,target],{color:'red',weight:2}).addTo(map);setTimeout(()=>map.removeLayer(poly),5000);}