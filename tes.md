# Modul 6 Manajemen Memori 2.pdf

> **PDF Context** | Pages: `18/19` | Title: `Modul 6 Manajemen Memori 2`

# **Glosarium**

Untuk memahami semuanya. Bayangkan kamu mengerjakan tugas di meja kecil yang
hanya muat 3 buku (RAM), sedangkan bukunya ada ratusan di lemari perpustakaan (disk).
Mengambil buku dari meja itu cepat, mengambil dari lemari itu lambat. Ketika meja penuh
dan kamu butuh buku baru, satu buku di meja harus dikembalikan ke lemari. Cara memilih
buku yang dikembalikan itulah algoritma page replacement.

|Istilah|Arti dalam bahasa sederhana|
|---|---|
|Dasar: tempat data disimpan|Dasar: tempat data disimpan|
|Memori virtual|Trik sistem operasi (OS) agar program yang lebih besar dari RAM<br>tetap bisa jalan, karena hanya bagian yang dibutuhkan yang<br>dimuat ke RAM.|
|Demand paging|Page baru dimuat ke RAM hanya saat benar-benar diminta, bukan<br>semuanya di awal.|
|Page (halaman)|Potongan program berukuran tetap (misalnya 4 KB), diberi nomor:<br>page 0, 1, 2, dan seterusnya.|
|Frame|Satu slot (kotak) di RAM yang menampung tepat satu page.<br>“Capacity 3 frame” berarti RAM hanya muat 3 page sekaligus.|
|Kejadian saat program berjalan|Kejadian saat program berjalan|
|Reference string|Urutan nomor page yang diminta program dari waktu ke waktu,<br>misalnya 7, 0, 1, 2, 0, 3, …|
|Page hit|Page yang diminta sudah ada di frame. Cepat, tidak perlu ke disk.|
|Page fault|Page yang diminta belum ada di RAM sehingga harus diambil dari<br>disk (lambat). Kejadian normal, bukan error. Tujuan algoritma:<br>membuat jumlahnya sekecil mungkin.|
|Page replacement|Proses memilih page yang dikeluarkan dari RAM ketika semua<br>frame penuh dan ada page baru yang harus masuk.|
|Victim (korban)|Page yang terpilih untuk dikeluarkan. FIFO dan LRU hanya berbeda<br>dalam cara memilih korban.|
|Algoritma dan istilah pemrograman|Algoritma dan istilah pemrograman|

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 1

|FIFO|First In, First Out: yang paling lama berada di RAM dikeluarkan lebih<br>dulu, seperti antrean kasir. Tidak peduli seberapa sering page itu<br>dipakai.|
|---|---|
|LRU|Least Recently Used: yang paling lama tidak dipakai dikeluarkan.<br>Setiap page dipakai, ia dianggap “baru”.|
|Queue (antrean)|Struktur data yang mengeluarkan elemen sesuai urutan masuk.<br>Dipakai FIFO di kode C++.|
|O(1)|Waktu kerja tetap, tidak bergantung jumlah data. FIFO cukup<br>mengambil depan antrean (O(1)), sedangkan LRU di kode harus<br>memindai semua frame untuk mencari yang terlama.|
|Konsep lanjutan|Konsep lanjutan|
|Locality of reference|Kebiasaan program memakai ulang page yang baru saja dipakai.<br>Inilah alasan LRU biasanya lebih baik.|
|Belady’s anomaly|Keanehan pada FIFO: jumlah frame ditambah, jumlah page fault<br>justru naik.|
|Stack algorithm|Algoritma yang isi frame-nya selalu menjadi bagian dari isi frame<br>bila frame ditambah. LRU termasuk, sehingga tidak kena Belady’s<br>anomaly.|
|Clock / second<br>chance|Pendekatan hemat biaya yang meniru LRU. Dipakai OS sungguhan<br>karena LRU murni terlalu mahal untuk dicatat.|
|Thrashing|Sistem terlalu sering memindahkan page antara RAM dan disk<br>sehingga hampir tidak sempat bekerja.|

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 2

# **Peta Konsep**

Melanjutkan Modul Manejemen Memori 1 kemarin, kita lanjut ke bagian G yang akan

membahas alokasi non-kontigu (paging dan segmentasi) sebagai solusi atas fragmentasi,

dan Bagian H membahas memori virtual yang memungkinkan memori disk dipakai sebagai

perpanjangan RAM.

## **G. Teknik Alokasi Non-Kontigu (Paging vs. Segmentasi)**

Pada alokasi non-kontigu, proses dipecah menjadi bagian-bagian yang dapat ditempatkan

di lokasi berbeda pada memori fisik. Proses tidak lagi membutuhkan satu blok yang

berurutan, sehingga memori terpakai lebih efisien dan fragmentasi eksternal dapat

dihindari.

●​ **Paging:** Membagi memori logis menjadi Page dan memori fisik menjadi Frame

berukuran tetap (misal 4 KB). Alamat logis terdiri dari nomor page (p) dan offset (d).

**Page table** memetakan setiap page ke nomor frame (f), sehingga alamat fisik = f ×

ukuran page + d.

●​ **Segmentasi:** Membagi memori logis berdasarkan unit fungsi (Code, Data, Stack,

Heap) dengan ukuran variabel. Alamat logis terdiri dari nomor segmen (s) dan

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 3

> **[Image Description (AI)]:** The image displays a hierarchical mind map titled "Manajemen Memori" (Memory Management) that branches into five main color-coded categories: Dasar (Basics), Alokasi Kontigu (Contiguous Allocation), Masalah Fragmentasi (Fragmentation), Alokasi Non-Kontigu (Non-Contiguous Allocation), and Memori Virtual (Virtual Memory). Each category contains specific sub-topics, such as "Hirarki Memori" under Basics, "Partisi Tetap" under Contiguous Allocation, "Fragmentasi Internal" under Fragmentation, "Paging" under Non-Contiguous Allocation, and "Swapping & Swap Space" under Virtual Memory.

offset (d). Segment table menyimpan base dan limit tiap segmen. Akses sah jika d <

limit, dan alamat fisik = base + d.

|Aspek|Paging|Segmentasi|
|---|---|---|
|Ukuran unit|Tetap (page = frame)|Bervariasi sesuai segmen|
|Pembagian oleh|OS dan hardware (tidak terlihat<br>programmer)|Mengikuti struktur logis program|
|Tabel translasi|Page table (nomor frame)|Segment table (base dan limit)|
|Fragmentasi|Internal (pada page terakhir proses)|Eksternal|
|Proteksi dan berbagi|Per page|Per segmen (lebih alami)|

### **Praktik**

Untuk melihat ukuran page fisik sistem nyata kita gunakan perintah getconf,

sedangkan logika translasi Page Table vs Segment Table kita praktikkan dengan C++.

**1. Mengecek Page Size Asli Linux:**

Perintah getconf menampilkan nilai konfigurasi sistem, dan PAGESIZE adalah ukuran satu

page memori dalam byte. Hasil output 4096 menunjukkan sistem Linux kalian

menggunakan ukuran Page/Frame fisik 4 KB.

**2. Kode C++ Translasi Paging vs Segmentasi (translation.cpp):**

**3. Eksekusi Terminal:**

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 4

> **[Image Description (AI)]:** The image displays terminal output from a C++ program named "translation" that demonstrates memory address translation. Section A shows paging translation converting logical address 9500 (Page 2, Offset 1300) to physical address 34076 via Frame 8. Section B shows segmentation translation converting logical address (Segment 1, Offset 250) to physical address 6550 with "Valid Access" status.

**4. Cara Membaca Keluaran dan Memahami**

Sebelum melihat tabel hasil, biasakan membaca keluaran dengan tiga pertanyaan: apa

yang tampil di layar, apa artinya, dan kenapa nilainya demikian.

●​ **Keluaran getconf PAGESIZE:** satu angka saja, misalnya 4096. Artinya satu

page/frame berukuran 4096 byte (4 KB). Angka ini menjadi pembagi dan pengali di

semua rumus paging, jadi catat dulu sebelum menghitung.

●​ **Keluaran program translation (paging):** baca dari atas ke bawah dengan urutan

yang sama seperti perhitungan.

○​ Nomor page = alamat logis ÷ ukuran page, hasil bagi bulat.

○​ Offset = sisa bagi.

○​ Nomor frame diambil dari page table.

○​ Alamat fisik = (frame × ukuran page) + offset.

Contoh: 9500 ÷ 4096 menghasilkan page 2, sisa 1308. Page 2 dipetakan ke frame 8,

sehingga alamat fisik = 8 × 4096 + 1308 = 34076.

●​ **Keluaran program translation (segmentasi):** periksa dulu apakah offset lebih kecil

dari limit. Jika ya, program menampilkan Valid Access dan alamat fisik = base +

offset (6300 + 250 = 6550). Jika tidak, akses ditolak melalui trap, bukan dihitung.

●​ **Cara memahami hasilnya:** pada paging offset selalu muat di dalam satu page,

sehingga tidak perlu cek limit. Pada segmentasi ukuran segmen berbeda-beda,

sehingga cek limit wajib dilakukan sebelum alamat fisik dihitung.

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 5

●​ **Cek mandiri:** hitung dulu secara manual di kertas, lalu cocokkan dengan keluaran

program. Jika berbeda, periksa kembali ukuran page dan nomor frame yang

dipakai.

**5. Hasil Pengamatan**

**A. Translasi paging (alamat logis 9500, ukuran page 4096 byte):**

|Langkah|Perhitungan|Hasil|
|---|---|---|
|Nomor page|9500 ÷ 4096 (hasil bagi bulat)|Page 2|
|Ofset|9500 − (2 × 4096) = 9500 − 8192|1308 byte|
|Cari frame di page table|Page 2→ Frame 8|Frame 8|
|Alamat fsik|(8 × 4096) + 1308 = 32768 + 1308|**34076**|

**B. Translasi segmentasi (alamat logis: segmen 1, offset 250):**

|Langkah|Perhitungan|Hasil|
|---|---|---|
|Ambil entri segment table|Segmen 1 memiliki base 6300|Base = 6300|
|Cek batas (limit)|Ofset 250 harus lebih kecil dari limit|Valid Access|
|Alamat fsik|6300 + 250|6550|

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 6

> **[Image Description (AI)]:** The diagram illustrates paging translation for a logical address of 9500 with a 4096-byte page size, calculating Page 2 and Offset 1308. It shows Page 2 mapping to Frame 8 in the page table, which points to Frame 8 in physical memory (RAM). The final physical address is computed as 34076 (8 x 4096 + 1308).

> **[Image Description (AI)]:** The diagram illustrates segment translation where a logical address (Segment 1, Offset 250) is mapped via a Segment Table. The table shows Segment 1 has a Base of 6300 and a Limit > 250, validating the offset. The resulting physical address is calculated as Base + Offset, yielding 6300 + 250 = 6550.

●​ **Pada paging**, alamat logis dipecah dengan pembagian dan sisa bagi terhadap

ukuran page. Karena ukuran page tetap, translasinya sederhana dan tidak pernah

menimbulkan fragmentasi eksternal.

●​ **Pada segmentasi**, alamat fisik dihitung dari base segmen ditambah offset, dan

setiap akses harus melewati pengecekan limit (400). Jika offset melebihi limit, akses

ditolak melalui trap seperti pada Bagian C. Nilai base 6300 dihitung balik dari hasil

program (6550 − 250).

●​ **Perbedaan utamanya:** page berukuran tetap dan tidak terlihat oleh programmer,

sedangkan segmen berukuran variabel dan mengikuti struktur logis program.

## **H. Memori Virtual, Swapping, dan Page Replacement**

●​ **Memori virtual:** Memungkinkan program yang melebihi kapasitas RAM tetap

berjalan dengan memuat bagian yang dibutuhkan saja (demand paging).

●​ **Page fault:** Terjadi saat proses mengakses halaman yang belum berada di RAM

sehingga kernel perlu memuatnya. Page fault normal berbeda dari akses ilegal yang

menyebabkan SIGSEGV.

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 7

●​ **Swapping:** Pemindahan sementara halaman atau proses yang tidak aktif dari RAM

ke penyimpanan sekunder untuk membebaskan memori.

●​ **Swap Space:** Area khusus pada HDD/SSD yang digunakan sebagai ekstensi RAM

fisik.

●​ **Page Replacement:** Mekanisme memilih halaman yang akan diganti saat RAM

penuh, menggunakan algoritma seperti FIFO atau LRU.

●​ **Thrashing:** Kondisi ketika sistem terlalu sering memindahkan halaman antara RAM

dan disk sehingga kinerja menurun drastis.

> **[Image Description (AI)]:** This flowchart illustrates the virtual memory page fault handling process, starting with "1. CPU mengakses alamat virtual" and checking if the page is in RAM via the page table. If not found ("Tidak"), it triggers a "3. PAGE FAULT" trap, leading to searching the disk, checking for free RAM frames, and potentially performing page replacement (FIFO/LRU) before swapping the page in and updating the page table. The process concludes by repeating the failed instruction ("9. Ulangi instruksi yang gagal tadi").

|Algoritma|Halaman yang dipilih sebagai<br>korban|Catatan|
|---|---|---|
|FIFO|Page yang paling lama berada di<br>memori.|Sederhana, tetapi bisa mengeluarkan<br>page yang sering dipakai.|

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 8

> **[Image Description (AI)]:** The image shows a table row labeled "LRU" with two columns of Indonesian text. The first column states "Page yang paling lama tidak diakses" (Page not accessed for the longest time), and the second column notes "Umumnya lebih baik karena mengikuti pola penggunaan, namun butuh pencatatan waktu akses" (Generally better because it follows usage patterns, but requires access time recording).
### **Praktik**

Praktik berikut menambahkan swap file 1 GB ke sistem Linux Anda. Jika ingin 2 GB, ganti 1G

dengan 2G. Pada sistem kecil, 1–2 GB sering cukup; jika memakai hibernasi, swap harus

setidaknya sebesar RAM. Jalankan semua perintah dengan sudo. Sebelum lanjut ke ke

langkah-langkahnya, baca terlebih dahulu hal yang harus diperhatikan di bawah ini.

**Berapa banyak ruang swap yang harus dibuat?**

Untuk sistem dengan RAM kurang dari 2 GB, swap sebesar dua kali RAM adalah titik awal

yang umum. Untuk RAM 2–8 GB, swap seukuran RAM biasanya sudah cukup. Untuk RAM

lebih dari 8 GB, swap 4–8 GB adalah batas atas yang wajar, kecuali Anda memakai

hibernasi. Dalam hal itu swap harus setidaknya seukuran RAM.

**Bagaimana cara mengubah ukuran file swap yang ada?**

Nonaktifkan swap saat ini, buat ulang file dengan ukuran baru, format ulang, lalu aktifkan

kembali:

> **[Image Description (AI)]:** The image displays a sequence of five Linux terminal commands used to configure a swap file. The commands are: 'sudo swapoff /swapfile', 'sudo fallocate -l 2G /swapfile', 'sudo chmod 600 /swapfile', 'sudo mkswap /swapfile', and 'sudo swapon /swapfile'.

**Cara Menambahkan File Swap**

**1.** Buat file yang akan digunakan untuk swap:

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 9

Jika fallocate tidak terpasang, atau muncul pesan fallocate failed: Operation not supported,

buat file swap dengan perintah berikut:

**2.** Konfirmasi ukuran file:

**3.** Atur izin agar hanya root yang dapat membaca dan menulis file swap:

**4.** Atur file sebagai area swap Linux dengan mkswap:

**5.** Aktifkan swap:

**6.** Agar swap tetap aktif setelah reboot (opsional pada praktikum), tambahkan baris berikut

ke file /etc/fstab. Jika dilakukan, hapus baris ini saat menghapus file swap di bagian akhir.

**7.** Verifikasi bahwa swap aktif dengan swapon atau free. Contoh keluaran berikut berasal

dari ubuntu dengan RAM 488 MB. Nilai di sistem Anda akan berbeda, dan pada swap yang

baru dibuat kolom USED biasanya masih rendah atau 0.

Contoh keluaran:

> **[Image Description (AI)]:** The image displays a system table showing swap file details with columns for NAME, TYPE, SIZE, USED, and PRIO. The single entry is "/swapfile" of type "file", with a size of 1024M, 507.4M used, and a priority of -1.

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 10

Contoh keluaran:

> **[Image Description (AI)]:** The image displays a system memory usage table with columns for total, used, free, shared, buff/cache, and available. The 'Mem' row shows 488M total, 158M used, 83M free, 2.3M shared, 246M buff/cache, and 217M available. The 'Swap' row indicates 1.0G total, 506M used, and 517M free.

**Cara Menyesuaikan Nilai Swappiness**

Swappiness mengontrol seberapa mudah kernel memindahkan page memori ke swap. Nilai

default-nya 60 pada sebagian besar distribusi. Periksa nilai saat ini dengan perintah sysctl:

Contoh keluaran:

Nilai yang lebih rendah membuat page bertahan lebih lama di RAM. Ini cocok untuk

desktop dan server database dengan swap pada disk. Sistem yang memakai zram justru

menginginkan nilai yang jauh lebih tinggi. Untuk mengubah sementara (kembali ke semula

setelah reboot):

**Cara Menghapus File Swap**

**1.** Nonaktifkan swap:

**2.** Hapus baris /swapfile none swap defaults 0 0 dari file /etc/fstab (jika sebelumnya

ditambahkan).

**3.** Hapus file swap dengan rm:

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 11

|Perintah|Arti|
|---|---|
|free -h|Menampilkan ringkasan pemakaian memori. Baris Mem: untuk RAM dan<br>baris Swap: untuk swap. Opsi -h menampilkan satuan mudah dibaca (Mi,<br>Gi).|
|swapon --show|Menampilkan daftar area swap yang aktif beserta kolom NAME, TYPE, SIZE,<br>USED, dan PRIO.|
|fallocate -l 1G|Menyiapkan berkas berukuran 1 GiB dengan cepat tanpa menuliskan<br>datanya satu per satu.|
|mkswap|Menulis penanda khusus pada berkas sehingga dikenali sebagai area swap<br>(sekaligus memberi UUID).|
|swapon / swapof|Mengaktifkan / menonaktifkan area swap. Saat swapof, isi swap<br>dikembalikan ke RAM, sehingga RAM harus cukup.|

**Memantau Aktivitas Page Swapping (Swap-In / Swap-Out) secara Real-Time**

Untuk mengamati kapan Linux melakukan pemindahan data dari RAM ke Swap Disk

(Swap-Out) atau sebaliknya (Swap-In), gunakan perintah pemantauan performa vmstat:

**1. Lihat total swap beserta jumlah page yang pernah di-swap sejak sistem menyala:**

**2. Pantau secara real-time, satu baris per detik (hentikan dengan Ctrl+C):**

Baris pertama keluaran vmstat 1 adalah rata-rata sejak sistem menyala. Baris berikutnya

menunjukkan kondisi tiap 1 detik.

**Cara Membaca Output vmstat:**

●​ Kolom si (Swap-In): Jumlah memori (dalam KB/detik) yang dibaca/dimuat dari disk

Swap kembali ke RAM.

●​ Kolom so (Swap-Out): Jumlah memori (dalam KB/detik) yang dipindahkan/ditulis

dari RAM ke disk Swap.

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 12

|Kolom|Arti|
|---|---|
|swpd|Jumlah swap yang sedang terpakai (KB).|
|free|Jumlah RAM yang masih kosong (KB).|
|cache|Memori yang dipakai sebagai page cache untuk mempercepat akses berkas.|
|si dan so|Swap-in dan swap-out per detik (KB/s). Kolom terpenting pada praktik ini.|
|bi dan bo|Blok yang dibaca dari dan ditulis ke perangkat penyimpanan per detik.|
|wa|Persentase waktu CPU yang menunggu I/O. Nilai tinggi dapat menandakan sistem<br>sibuk mengakses disk.|

**Memicu Swap-Out dan Swap-In Sungguhan**

Pada bagian A swap sudah aktif, tetapi belum terpakai karena RAM masih lega (kolom

USED pada swapon --show masih 0B). Agar kernel benar-benar memindahkan page dari

RAM ke disk, kita jalankan program yang memakai memori lebih besar daripada jatah

RAM-nya. Jatah RAM program dibatasi dengan cgroup, sehingga hanya program ini yang

terdorong ke swap dan sistem lain tidak terganggu. Pastikan swap file masih aktif.

**1. Buat program pemakai memori (memhog.cpp):**

**2. Kompilasi:**

**3. Jalankan memhog dan pantau swapping dalam satu terminal:**

> **[Image Description (AI)]:** The image displays a shell script snippet that runs a systemd scope with MemoryMax=100M and MemorySwapMax=200M, executing a memory hog process (./memhog 250) in the background. It concurrently runs vmstat 1 8, sleeps for 8 seconds, then executes swapon --show and free -h, followed by vmstat 1 10, and finally waits for all background processes to complete.

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 13

Program meminta 250 MB, sedangkan jatah RAM-nya hanya 100 MB. Sisanya (sekitar 150

MB) dipaksa kernel ke swap file. Pada fase 1 amati kolom so pada vmstat dan kolom USED

pada swapon --show naik. Pada fase 2 (tiap 3 detik program membaca ulang semua page)

amati kolom si naik karena page dimuat kembali dari disk.

**4. Setelah program selesai dan pengamatan dicatat, nonaktifkan dan hapus swap file**

**(lihat Cara Menghapus File Swap pada bagian A):**

> **[Image Description (AI)]:** The image displays a terminal snippet with two Linux commands: "sudo swapoff /swapfile" and "sudo rm /swapfile". These commands are used to disable and then delete the swap file located at the root directory.

**Algoritma Page Replacement FIFO vs LRU (C++)**

kode C++ ini mensimulasikan hitungan statistik hit/miss algoritma penggantian halaman

yang berjalan di dalam kernel OS:

**Download kode C++ replacement.cpp:**

**Eksekusi Terminal:**

> **[Image Description (AI)]:** The image displays a text output comparing page replacement algorithms with a capacity of 3 frames. It reports a total of 9 page faults for the FIFO algorithm and 8 page faults for the LRU algorithm.

**1. Apa masalah yang diselesaikan?**

RAM kecil, sedangkan program memerlukan banyak page. Setiap kali program meminta

page, OS memeriksa apakah page itu ada di RAM. Kalau ada, itu **hit** dan cepat. Kalau tidak,

terjadi **page fault** : OS harus mengambilnya dari disk, dan bila RAM sudah penuh, OS harus

lebih dulu memilih satu “korban” untuk dikeluarkan.

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 14

> **[Image Description (AI)]:** The diagram illustrates a virtual memory paging system where a program requests a page, checking RAM (labeled "cepat, kecil") first for a fast HIT. If the page is not in RAM, a PAGE FAULT occurs, requiring the OS to load it from Disk (labeled "lambat, besar"), which contains pages 3 through 7. The text notes that when RAM is full, a page must be evicted using FIFO or LRU algorithms.

Disk jauh lebih lambat daripada RAM, jadi algoritma yang baik adalah yang “memilih

korban dengan tepat” sehingga page fault sesedikit mungkin. FIFO dan LRU adalah dua

aturan pemilihan korban yang dibandingkan oleh program replacement.cpp.

**3. Data uji yang dipakai**

●​ Reference string: **7, 0, 1, 2, 0, 3, 0, 4, 2, 3** (10 akses).

●​ Kapasitas: **3 frame**, artinya RAM hanya muat 3 page.

●​ Hasil program: **FIFO = 9 fault**, **LRU = 8 fault** .

Dua gambar berikut menelusuri ke-10 akses itu kolom demi kolom. Cara membacanya

sama untuk keduanya: baca dari kiri ke kanan; setiap kolom adalah satu akses. Baris

“Akses” adalah page yang diminta, tiga baris “Frame” adalah isi RAM sesudah akses itu, lalu

baris “Hasil” dan “Korban”.

**4. FIFO langkah demi langkah**

FIFO hanya melihat kapan page masuk. Angka kecil di tiap kotak adalah urutan masuknya,

dan yang bernilai terkecil adalah korban berikutnya.

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 15

> **[Image Description (AI)]:** The image displays a FIFO page replacement algorithm table tracking memory access sequences (7, 0, 1, 2, 0, 3, 0, 4, 2, 3) across three frames. The "Hasil" row indicates a single HIT at the 5th access (page 0) and FAULTs for all other accesses, while the "Korban" row shows the specific pages evicted during faults (e.g., -7, -0, -1, -2, -3). Green cells highlight newly loaded pages, and blue cells mark the hit.

Akibatnya, pada akses ke-6 page 0 yang baru saja dipakai justru menjadi yang tertua dan

dikeluarkan (−0), padahal page 0 dibutuhkan lagi di akses ke-7 sehingga langsung fault lagi.

Total: **9 fault** .

**5. LRU langkah demi langkah**

LRU melihat **kapan page terakhir dipakai** . Angka kecil di tiap kotak adalah waktu

pemakaian terakhir, dan yang terkecil (paling lama menganggur) menjadi korban.

Karena page 0 selalu diperbarui, LRU memilih korban lain (page 1, lalu 2, 3, 4). Page 0 baru

dikeluarkan di akses ke-10. Total: **8 fault** .

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 16

> **[Image Description (AI)]:** The image displays a table illustrating the LRU (Least Recently Used) page replacement algorithm, with the title "LRU: korban = yang paling lama tidak dipakai". The table tracks memory access sequences across three frames, showing page numbers, timestamps, and results (FAULT in red, HIT in blue), with a "Korban" (victim) row indicating which pages are evicted (e.g., -7, -1, -2, -3, -0). A legend explains that small numbers in frame cells indicate the last time a page was used, with green for loaded pages and blue for hits.

**6. Titik pisah: di mana keduanya berbeda?**

FIFO dan LRU identik pada lima akses pertama. Perbedaan muncul pada **akses ke-6**, saat

page 3 diminta dan RAM penuh. Isi RAM sama (page 2, 0, 1), tetapi penanda yang dibaca

tiap algoritma berbeda.

Inilah inti pelajarannya: page 0 baru dipakai di akses ke-5, jadi membuangnya adalah

keputusan yang buruk. LRU melihat riwayat pemakaian dan menghindarinya, FIFO tidak.

**7. Perbandingan hasil**

Selisihnya hanya 1 fault karena datanya pendek. Pada reference string yang panjang

dengan pola pemakaian berulang (locality of reference), selisih ini biasanya melebar. Satu

contoh kecil belum cukup untuk menyimpulkan seberapa besar keunggulan LRU.

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 17

> **[Image Description (AI)]:** The image compares FIFO and LRU page replacement algorithms for a RAM state before accessing page 6. In the FIFO diagram, page 0 (entered at step 2) is marked as the "KORBAN" (victim) because it was the earliest to enter. In the LRU diagram, page 1 (last used at step 3) is marked as the "KORBAN" because it has been unused the longest.

> **[Image Description (AI)]:** The image displays a step chart comparing cumulative page faults for FIFO and LRU algorithms over 10 accesses, showing FIFO consistently higher than LRU. A bar chart on the right summarizes the total page faults, with FIFO at 9 and LRU at 8. The left chart's x-axis is labeled "Akses ke-" and y-axis "Fault kumulatif", while the right chart is titled "Total page fault".

**8. Bonus: Belady’s anomaly**

Wajarnya, menambah frame mengurangi page fault. Namun pada FIFO tidak selalu begitu.

Dengan string **1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5**, FIFO menghasilkan 9 fault pada 3 frame tetapi 10

fault pada 4 frame. LRU tidak mengalaminya (10 fault pada 3 frame, turun menjadi 8 pada

4 frame).

**9. Ringkasan**

●​ **FIFO** memilih korban berdasarkan kapan masuk. Sederhana (antrean, O(1)), tetapi

bisa membuang page yang sedang sering dipakai.

●​ **LRU** memilih korban berdasarkan kapan terakhir dipakai. Umumnya lebih sedikit

fault karena memanfaatkan locality of reference, tetapi perlu mencatat waktu akses.

●​ Pada OS sungguhan, LRU murni terlalu mahal sehingga dipakai pendekatannya,

misalnya Clock / second chance.

●​ FIFO bisa kena Belady’s anomaly, LRU tidak karena termasuk stack algorithm.

​

MATA KULIAH / INFORMATIKA UNMUL

​ ​ 18

> **[Image Description (AI)]:** This line chart illustrates Belady's anomaly for the string 1,2,3,4,1,2,5,1,2,3,4,5, plotting Total page fault against Jumlah frame (1-6). It compares FIFO (red) and LRU (blue) algorithms, showing that FIFO exhibits an anomaly where increasing frames from 3 to 4 causes page faults to rise from 9 to 10, while LRU consistently decreases or stays flat.
