Soal 1 - Guess the Output (25 menit)

Author:

Berapa

Problem Statements (Simple)
what’s gen(4) recursive tree?
how many elements are in gen(6)?

Soal 2 - Donasi VTuber (20 menit)

Author:

keaktifan chat (chat frequency per stream)

Diberikan sebuah list of dictionary berisi data penonton dengan key: Username, Subscribed (True/False), member(jumlah bulan, mulai dari 0), money donated, watch time, dan chat frequency per stream.Urutkan list tersebut menggunakan .sort(key=...) berdasarkan urutan prioritas berikut:Penalti Spammer: Penonton dengan chat frequency per stream lebih dari 150 langsung turun ke urutan paling bawah.Subscribed: Penonton yang subscribe (True) di atas yang tidak (False).Donasi: money donated terbesar di atas.Skor Loyalitas: watch time * (member + 1) terbesar di atas.Keaktifan Chat: chat frequency per stream terbesar di atas.Soal 3 - Tribute to Warren Buffet (40 menit)

Author:

Warren  Buffett,  seorang  investor  legendaris,  ingin  memaksimalkan  keuntungan  dari  investasi  sahamnya.  Sebagai  investor  yang  cerdas,  ia  selalu  berusaha
membeli saham ketika harganya rendah dan menjualnya ketika harganya meningkat.

Diberikan sebuah array prices, di mana prices[i] merepresentasikan harga saham suatu perusahaan pada hari ke-i. Warren Buffett ingin melakukan tepat satu
transaksi,  yaitu  membeli  satu  saham  pada  suatu  hari  dan  menjualnya  pada  hari  yang  berbeda  di  masa  depan.  Dengan  kata  lain,  ia  harus  membeli  saham
terlebih dahulu sebelum menjualnya.

Bantulah Warren Buffett menentukan keuntungan maksimum (maximum profit) yang dapat diperoleh dari transaksi tersebut.
Jika  tidak  ada  transaksi  yang  dapat  menghasilkan  keuntungan,  kembalikan  0.  TULIS  PROGRAM  DALAM  BAHASA  PYTHON  [ALUR  LOGIKA  VALID  AKAN
DIBERIKAN POIN TAMBAHAN]

Input:
7 1 5 3 6 4

Output:
5

Input:
7 6 4 3 1

Output:
0

Penjelasan:
Warren Buffett membeli saham pada hari ke-2 dengan harga 1, kemudian
menjualnya pada hari ke-5 dengan harga 6.
Keuntungan yang diperoleh adalah, Profit = 6 - 1 = 5

Dengan demikian, keuntungan maksimum yang dapat diperoleh adalah 5. Perlu
diperhatikan bahwa Warren Buffett tidak dapat membeli saham pada hari ke-2
dan menjualnya pada hari ke-1, karena pembelian harus dilakukan sebelum
penjualan.

Penjelasan:
Pada kondisi ini, harga saham terus mengalami penurunan. Tidak
ada kesempatan untuk menjual saham dengan harga lebih tinggi
daripada harga pembeliannya.
Oleh karena itu, Warren Buffett memutuskan untuk tidak
melakukan transaksi, sehingga keuntungan maksimum yang
diperoleh adalah 0.

Deskripsi SoalSoal 4 - Fill in The Blanks (15 menit)

Author:

Soal cerita untuk Fill in The Blanks

Tampilkan  slide  ini  4-5  menit,  lalu  next  ke  slide  berikutnya.  jika  ada  yang  mau  melihat  soal
cerita  kembali,  silahkan  hubungi  asdos  yang  mengawas  dan  slide  akan  diganti  berdasarkan
persetujuan kelas

Ayunda Risu ingin berkolaborasi dengan sesama content creator, tetapi sulit menemukan yang punya kepribadian dan selerahumor yang sama. Bantulah Risu membuat sistem pencarian untuk menyaring miliaran content creator di database (hanya untukkeperluan cerita, database sebenarnya tidak ada) dan menemukan 3 creator yang paling cocok dengannya.Inputrisu: list berisi 10 kepribadian Risu.creators: dictionary, key = nama creator, value = list berisi 10 kepribadian creator tersebut.KetentuanSemua kepribadian huruf kecil, tidak ada duplikat dalam satu list, dan semua list sudah terurut alfabetis (A-Z).Setiap kepribadian yang sama dengan milik Risu menambah 10% (maksimum 100%).Pengecekan "apakah kepribadian ini dimiliki creator?" wajib memakai jump search, bukan in.Dilarang mengurutkan seluruh creator. Simpan top 3 saja dengan membandingkan setiap creator baru terhadap daftar top 3.Jika persentase sama, creator dengan nama lebih awal secara alfabet (A-Z) diprioritaskan.Terdapat minimal 3 creator.FUNGSI search(arr, target):    n    <- panjang arr    step <- akar(n), dibulatkan ke bawah    prev <- 0    SELAMA prev masih di dalam arr DAN           elemen TERAKHIR dari blok yang sedang dicek < target:        prev <- prev + step    UNTUK i dari prev sampai akhir blok (jangan melewati n):        JIKA arr[i] = target: KEMBALIKAN True    KEMBALIKAN FalseFUNGSI is_better(skor_a, nama_a, skor_b, nama_b):    A lebih baik JIKA skor A lebih besar,    ATAU skornya sama DAN nama A lebih awal secara alfabetFUNGSI top3(risu, creators):    top <- list kosong        (urut dari terbaik ke terburuk)    UNTUK setiap (nama, traits) di creators:        cocok <- 0        UNTUK setiap t di risu:            JIKA search(traits, t): cocok <- cocok + 1        skor <- cocok * 10        pos <- panjang top        UNTUK i dari 0 sampai panjang top - 1:            JIKA creator ini lebih baik dari top[i]:                pos <- i ; berhenti        sisipkan (skor, nama) di posisi pos        JIKA panjang top lebih dari 3: buang elemen terakhir    KEMBALIKAN topLengkapi kode di samping kiri berdasarkanpseudocode dibawah ini !!FUNGSI search(arr, target):    n    <- panjang arr    step <- akar(n), dibulatkan ke bawah    prev <- 0    SELAMA prev masih di dalam arr DAN           elemen TERAKHIR dari blok yang sedang dicek < target:        prev <- prev + step    UNTUK i dari prev sampai akhir blok (jangan melewati n):        JIKA arr[i] = target: KEMBALIKAN True    KEMBALIKAN FalseFUNGSI is_better(skor_a, nama_a, skor_b, nama_b):    A lebih baik JIKA skor A lebih besar,    ATAU skornya sama DAN nama A lebih awal secara alfabetFUNGSI top3(risu, creators):    top <- list kosong        (urut dari terbaik ke terburuk)    UNTUK setiap (nama, traits) di creators:        cocok <- 0        UNTUK setiap t di risu:            JIKA search(traits, t): cocok <- cocok + 1        skor <- cocok * 10        pos <- panjang top        UNTUK i dari 0 sampai panjang top - 1:            JIKA creator ini lebih baik dari top[i]:                pos <- i ; berhenti        sisipkan (skor, nama) di posisi pos        JIKA panjang top lebih dari 3: buang elemen terakhir    KEMBALIKAN top