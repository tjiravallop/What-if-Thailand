// Photo dates come from the source pages' date fields and camera metadata.
// travel is the horizontal displacement in pixels from centre to one pan limit.
const credits = {
  cc0: ['CC0 1.0','https://creativecommons.org/publicdomain/zero/1.0/'],
  pd: ['Public domain','https://creativecommons.org/publicdomain/mark/1.0/'],
  by: ['CC BY 4.0','https://creativecommons.org/licenses/by/4.0/'],
  sa: ['CC BY-SA 4.0','https://creativecommons.org/licenses/by-sa/4.0/']
}
const locations = [
  ['paragon','สยามพารากอน','SIAM PARAGON','2026-11-05','Siam_Paragon_20261105.jpg','DvTor8303','cc0',
   'ลานหน้าห้าง','นัดรวมตัวใต้หลังคาสีทอง แต่ประตูกระจกทุกบานล็อกพร้อมกัน',
   'เก็บทรงกระจกพับจีบและจานสีทองเหนือทางเข้า ลดป้ายโฆษณาและเปิดพื้นที่หน้าประตู',[36,92,193]],
  ['central','เซ็นทรัลเวิลด์','CENTRALWORLD','2026-11-04','CentralWorld_20261104_(1).jpg','DvTor8303','cc0',
   'ราชประสงค์','ประกาศอพยพดังไปทั่วแยก แต่คนที่อยู่อีกฝั่งถนนกลับไม่ได้ยิน',
   'ยึดแนวโครงทแยงสีขาวและหอด้านซ้าย ตัดรถกับของตกแต่งเทศกาล',[29,88,204]],
  ['iconsiam','ไอคอนสยาม','ICONSIAM','2026-06-17','ICONSIAM_at_twilight_01.JPG','Abasaa','pd',
   'ลานฝั่งแม่น้ำ','เรือเที่ยวสุดท้ายกำลังเทียบท่า ขณะที่ไฟในห้างดับไล่ลงมาทีละชั้น',
   'ใช้ผนังกระจกโค้งและยอดหลังคาพับ ย้ายมุมกล้องขึ้นลานริมแม่น้ำ ตัดเต็นท์และป้ายร้าน',[30,86,186]],
  ['mbk','เอ็มบีเค เซ็นเตอร์','MBK CENTER','2026-06-18','MBK_Center_01.JPG','Abasaa','pd',
   'แยกปทุมวัน','ฝูงชนบนทางเชื่อมหยุดเดินพร้อมกัน เหลือเพียงเสียงฝีเท้าจากอีกฟาก',
   'คงมวลผนังเจาะรูและทางเชื่อม ลดป้ายร้านค้าและสิ่งกีดขวางหน้าห้าง',[32,91,199]],
  ['asiatique','เอเชียทีค','ASIATIQUE SKY','2026-06-17','Asiatique_The_Riverfront_at_nignt_07.jpg','Abasaa','pd',
   'ลานชิงช้าสวรรค์','มีคนส่งสัญญาณจากกระเช้าสูงสุด ทั้งที่ปิดรับผู้โดยสารไปแล้ว',
   'ถอยกล้องจากจุดขายตั๋วให้เห็นวงล้อและทางเดินพร้อมกัน ย้ายแสงกลางคืนมาเป็นหัวค่ำ',[25,77,210]],
  ['victory','อนุสาวรีย์ชัยสมรภูมิ','VICTORY MONUMENT','2026-08-22','BTS_Skytrain_EMU-A2_at_Victory_Monument_Station_3.jpg','Warikowit','by',
   'มุมสูงเหนือวงเวียน','รถไฟขบวนเดียวที่ยังแล่นผ่านวงเวียนไม่หยุดรับคนสักสถานี',
   'เก็บแนวเสาอนุสาวรีย์และโค้งรางรถไฟฟ้า เติมทางเดินสมมติด้านหน้าเพื่อจัดตัวละคร',[21,79,184]],
  ['benjakitti','สวนเบญจกิติ','BENJAKITTI  /  ONE BANGKOK','2026-06-26','Benjakitti_Park_&_One_Bangkok_(2026)_-_IMG_01.jpg','Chainwit.','by',
   'มองไปทาง One Bangkok','ไฟบนยอดตึกฝั่งตรงข้ามกะพริบเป็นจังหวะเดียวกับคลื่นในบึง',
   'อิงแนวกลุ่มอาคารเหนือยอดไม้ ถอยออกจากริมน้ำเพื่อเพิ่มลานเดิน เปลี่ยนแสงเช้าเป็นเย็น',[17,75,214]],
  ['arun','วัดอรุณราชวราราม','WAT ARUN','2026-01-05','Prangs_of_Wat_Arun_framed_by_a_pavilion,_Bangkok,_January_2026.jpg','Yuval Elias','sa',
   'ลานพระปรางค์','เสียงระฆังข้ามแม่น้ำดังขึ้น ขณะที่คนทั้งลานหยุดฟัง',
   'อิงสัดส่วนพระปรางค์สององค์ ลดลายกระเบื้องละเอียดและขยับมุมออกจากใต้ศาลา',[25,82,188]]
].map(([id,title,label,date,photo,author,rights,area,hook,notes,travel])=>({
  id,title,label,date,photo,author,area,hook,notes,travel,rain:.55,
  reference:'https://commons.wikimedia.org/wiki/File:'+encodeURIComponent(photo),
  license:credits[rights][0],terms:credits[rights][1],
  referenceStatus:'2026-photo-based-illustration',
  frame:[1080,1920],canvas:[1600,1920],offsetX:-260
}))
