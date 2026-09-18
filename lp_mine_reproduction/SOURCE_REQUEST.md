# Thong Tin Can Bo Sung De Tai Lap Dung Paper

Paper da chon: Yang Ye, Yu Zheng, Yukun Chen, Jianhua Feng, Xing Xie,
Mining Individual Life Pattern Based on Location History, MDM 2009.

Code standalone va phep kiem tra correctness da co. Tuy nhien, GeoLife 1.3 la
public release nam 2012; chua xac nhan dung cohort/snapshot tao Hinh 8 nam 2009.
Can nhung thong tin sau tu bo tai lieu cua co hoac tac gia:

1. **Du lieu Hinh 8:** archive goc, hoac danh sach user ID kem moc bat dau/ket
   thuc va bang chung mapping sang public release. Neu khong the chia se GPS,
   daily life sequences goc co arrival/duration theo user cung huu ich cho
   kiem chung nhanh mining; nhung chua kiem chung duoc toan bo preprocessing.
2. **Temporal coreset:** source code hoac kich thuoc subset, epsilon, tam noi
   rectangle, he so noi. PDF ghi `1 + 1/epsilon`; can xac nhan gia tri thuc su
   dung, khong tu dong sua thanh `1 + epsilon`.
3. **Support va ngay:** clock/timezone, parity theo ngay lich hay ngay quan sat,
   cach tinh ngay rong, noise, place lap va nhieu embedding cua cung pattern.
4. **So lieu doi chieu:** bang so Hinh 8 cho cac nguong 0.1..0.8, so user va
   pattern moi nguong, hoac output intermediate cua luot goc neu con luu.

Moc 0.73 khong du de chon preprocessing/epsilon: nhieu cach xu ly co the cho
so gan nhau nhung khong tai lap cung thi nghiem. Khi co input goc, can luu hash,
chay baseline tren cung split, doi chieu intermediate va ket qua truoc khi
chot cai tien. Khong can thay doi project hien tai de gui them cac file nay.

Trang thai: so sanh va code tham chieu da co; exact reproduction va cai tien
co y nghia tren dataset goc van chua hoan thanh. Xem RESULTS.md.
