// F3 · camera positions are normalized from -1 (left) to 1 (right).
// All coordinates use a 1080 x 1920 window centered on a 1600 x 1920 stage.
// Dates refer to the photographs. Newer site conditions still need checking.
const references = {
  platform: ["Train_leaving_Asok_Station.jpg", 2006, "มองข้ามราง เห็นเสาโค้งสีอ่อนและช่องเปิดกลางหลังคา ตรวจประตูกั้นชานชาลาจากภาพใหม่อีกครั้ง"],
  junction: ["Sukhumwit_Road_with_BTS_Asok_and_Asok_Montri_Rd.jpg", 2019, "มองตามแนวสุขุมวิท เห็นทางยกระดับด้านซ้ายและห้างด้านขวา ต้องเลือกทิศกล้องก่อนวางตึก"],
  skywalk: ["BTS_Asok_station,_Watthana,_Bangkok_10110,Thailand_-_panoramio.jpg", 2013, "ริมสถานีข้างห้างมีช่วงเปิดโล่งและราวเขียวขาว ยังไม่ยืนยันทางออกหรือหลังคาโค้งตลอดทางแบบในภาพร่าง"],
  metro: ["Sukhumvit_Station_-_entrance_no.3.jpg", 2016, "ทางออก 3 มีป้ายแขวนสีน้ำเงินและเพดานเป็นช่อง ป้ายตั้งในฉากยังเป็นแบบสมมติ"],
  park: ["Bangkok_Benjakiti_Park_2.jpg", 2015, "ทางเดินเลียบริมน้ำ มีต้นปาล์มและแปลงดอกไม้ บึงอยู่ขวา ใช้เทียบต้นไม้และอาคารฝั่งตรงข้าม"],

}
const locations = [
  ['platform','ชานชาลาอโศก','BTS ASOK  /  E4','Asok BTS Station Bangkok','Asok BTS station platform', [36,94,182], 0.06],
  ['junction','แยกอโศกมนตรี','SUKHUMVIT RD','Asok Montri Intersection Bangkok','Asok intersection Terminal 21 Bangkok',[28,99,208],1],
  ['skywalk','ทางเชื่อมเทอร์มินอล 21','SKYWALK','Terminal 21 Asok BTS Skywalk Bangkok','Terminal 21 Asok skywalk',[44,107,218],0],
  ['metro','ทางลง MRT สุขุมวิท','SUKHUMVIT  /  BL22','Sukhumvit MRT Station Entrance Bangkok','Sukhumvit MRT station entrance',[35,96,194],.75],
  ['park','ริมบึงเบญจกิติ','BENJAKITTI PARK','Benjakitti Park Lake Bangkok','Benjakitti Park lake skyline',[18,81,212],.55]
].map(([id,title,label,map,query,travel,rain])=>({
  id,title,label,travel,rain,referenceStatus:'photo-reviewed-draft',
  reference:'https://commons.wikimedia.org/wiki/File:'+references[id][0],
  photoYear:references[id][1], notes:references[id][2],
  map:'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(map),
  photos:'https://commons.wikimedia.org/wiki/Special:MediaSearch?type=image&search='+encodeURIComponent(query)
}))
