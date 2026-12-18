const $ = id => document.getElementById(id);
function chooseMovie(id){ $("movieSelect").value=id; $("booking").scrollIntoView({behavior:"smooth"}); }
async function api(url, data){
  const opts = data ? {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)} : {};
  const res=await fetch(url,opts); const result=await res.json();
  if(!res.ok) throw new Error(result.error || "Something went wrong"); return result;
}
async function registerUser(){
  try{const r=await api("/api/register",{name:$("name").value,email:$("email").value,password:$("password").value});$("accountMessage").textContent=r.message;location.reload();}
  catch(e){$("accountMessage").textContent=e.message;}
}
async function loginUser(){
  try{const r=await api("/api/login",{email:$("email").value,password:$("password").value});$("accountMessage").textContent=r.message;location.reload();}
  catch(e){$("accountMessage").textContent=e.message;}
}
$("bookingForm").addEventListener("submit",async e=>{
  e.preventDefault(); const msg=$("bookingMessage"); msg.textContent="Creating booking...";
  try{
    const seats=$("seats").value.split(",").map(s=>s.trim().toUpperCase()).filter(Boolean);
    const r=await api("/api/bookings",{movie_id:$("movieSelect").value,city:$("city").value,theatre:$("theatre").value,date:$("date").value,time:$("time").value,seats});
    msg.textContent=`${r.message} Booking ID: ${r.booking_id}. Demo total: ₹${r.total}. ${r.notification}`;
  }catch(err){msg.textContent=err.message;}
});
async function loadBookings(){
  try{const rows=await api("/api/my-bookings");$("myBookings").innerHTML=rows.length?rows.map(b=>`<p class="message">${b.movie_title} · ${b.show_date} · ${b.seats} · ${b.id}</p>`).join(""):"<p class='message'>No bookings yet.</p>";}
  catch(e){$("myBookings").textContent=e.message;}
}
async function filterMovies(){
  const q=$("search").value.toLowerCase(), lang=$("language").value;
  document.querySelectorAll(".movie-card").forEach(card=>{
    const text=(card.dataset.title+" "+card.innerText).toLowerCase();
    const langText=card.innerText;
    card.style.display=(text.includes(q)&&(!lang||langText.includes(lang)))?"":"none";
  });
}
$("search").addEventListener("input",filterMovies);$("language").addEventListener("change",filterMovies);
