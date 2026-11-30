"""Headlines and takeaways for the 17 catch-up earnings notes (20–25 Nov 2026): id, vi, fa, ar (written natively).
Farsi is written with Latin digits and converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_catchup1 import D
L = {}
L['id'] = {
 'SYM': ("Symbotic menaikkan pendapatan 26% menjadi US$778 juta dan menutup tahun penuh pertamanya dengan laba",
         "Pendapatan naik 26% dan laba bersih mencapai US$55 juta, berbalik dari rugi US$9 juta setahun sebelumnya. Sepanjang tahun fiskal 2026 pendapatan tumbuh 25% menjadi US$2,8 miliar dengan laba US$133 juta; untuk kuartal pertama Symbotic memproyeksikan pendapatan US$805–825 juta."),
 'J': ("Jacobs menaikkan nilai kontrak 24% menjadi US$28,7 miliar, melampaui proyeksi labanya sendiri, dan memperkirakan pertumbuhan dua digit pada 2027",
       "Pendapatan kotor naik 49% menjadi US$4,7 miliar, terutama dari biaya yang diteruskan ke klien; pendapatan bersih disesuaikan, ukuran yang lebih tepat untuk pekerjaan Jacobs sendiri, tumbuh 15,7% menjadi US$2,6 miliar. Laba per saham disesuaikan naik 26% menjadi US$2,20, dan proyeksi 2027 sebesar US$8,05–8,45."),
 'BURL': ("Penjualan Burlington naik 8%, tetapi penjualan toko sebanding hanya naik 1% setelah Oktober yang hangat; proyeksi kuartal keempat dipangkas",
          "Penjualan naik 8% menjadi US$2,93 miliar, terutama berkat toko baru, sementara penjualan toko sebanding hanya naik 1%. Laba per saham disesuaikan US$1,73 melampaui proyeksi perusahaan, tetapi proyeksi kuartal keempat dipangkas US$0,20 per saham karena biaya angkut dan bahan bakar yang lebih tinggi; proyeksi setahun penuh US$11,70–11,80."),
 'DKS': ("Dick’s menaikkan proyeksi tahunan berkat penjualan sebanding bisnis inti naik 2,6% dan Foot Locker sedikit positif; saham melonjak 15%",
         "Penjualan bersih naik 23% menjadi US$5,13 miliar karena Foot Locker sudah tercatat sepanjang kuartal. Penjualan sebanding naik 2,6% di Dick’s dan 0,5% di Foot Locker, laba per saham disesuaikan US$1,94, dan proyeksi tahunan dinaikkan menjadi US$11,45–12,30. Perusahaan membeli kembali saham senilai US$903 juta."),
 'SJM': ("Laba per saham disesuaikan Smucker melonjak 52% menjadi US$3,20 karena laba kopi hampir dua kali lipat; proyeksi tahunan dinaikkan",
         "Penjualan bersih turun 2% menjadi US$2,28 miliar karena harga kopi dan camilan anjing lebih rendah, tetapi laba per saham disesuaikan naik 52% menjadi US$3,20, termasuk US$0,22 dari pengembalian bea masuk, dan laba segmen kopi hampir dua kali lipat. Proyeksi laba per saham disesuaikan tahun fiskal 2027 dinaikkan menjadi US$10,80–11,20."),
 'BJ': ("BJ’s menaikkan penjualan sebanding 13,5% berkat harga bensin yang lebih tinggi dan meraup laba US$1,73 per saham, didorong penyelesaian gugatan senilai US$240 juta",
        "Total pendapatan naik 17,5% menjadi US$6,28 miliar dan penjualan sebanding tanpa bensin naik 4,1%, dengan jumlah anggota mencapai rekor. Laba per saham US$1,73 mencakup manfaat bersih sekitar US$240 juta dari penyelesaian gugatan soal biaya kartu, sebagian diimbangi pengeluaran terkait US$95 juta; proyeksi laba per saham disesuaikan setahun penuh naik menjadi US$5,10–5,30."),
 'NTNX': ("Nutanix melampaui semua target dengan pertumbuhan 15%, tetapi mengumumkan CEO-nya akan mundur; saham turun 15%",
          "Pendapatan dan ARR sama-sama tumbuh 15% menjadi US$772 juta dan US$2,63 miliar, dan margin operasi disesuaikan melonjak ke 32,1%. Pada hari yang sama Nutanix mengumumkan Rajiv Ramaswami akan mundur setelah penggantinya ditemukan, dan sahamnya turun 15,2%."),
 'LI': ("Li Auto mempersempit rugi, margin kotor pulih ke 16,7% dan arus kas bebas kembali positif; saham naik 11%",
        "Pendapatan naik 5,4% menjadi 28,8 miliar yuan (US$4,3 miliar) dengan 99.964 pengiriman, naik 7,2%. Margin kotor pulih ke 16,7% dari 11,0% pada kuartal kedua, rugi bersih menyusut menjadi 310 juta yuan, dan arus kas bebas positif 2,0 miliar yuan. Untuk kuartal keempat Li Auto memproyeksikan pendapatan naik 10–15%."),
 'FRO': ("Frontline meraup laba disesuaikan US$2,38 per saham dan menyebut pemesanan kapal tanker kuartal keempat tertinggi sepanjang sejarahnya",
         "Laba sebesar US$641 juta atau US$2,88 per saham, termasuk keuntungan US$111 juta dari penjualan kapal; laba disesuaikan US$531 juta atau US$2,38 per saham dibagikan seluruhnya sebagai dividen. Perusahaan sudah memesan 68% hari spot kapal tanker raksasanya untuk kuartal keempat dengan tarif sekitar US$562.600 per hari, hampir empat kali tarif kuartal ketiga."),
 'SMTC': ("Semtech menaikkan pendapatan 58% ke rekor US$423 juta berkat permintaan pusat data AI, tetapi sahamnya turun 17%",
          "Penjualan naik 58% dan margin operasi disesuaikan mencapai rekor 33,0%, sehingga laba per saham disesuaikan naik menjadi US$1,17 dari US$0,48. Semtech memproyeksikan penjualan kuartal keempat US$480 juta dan laba per saham disesuaikan US$1,33, namun saham turun 17% di tengah aksi jual saham perangkat keras AI."),
 'ANF': ("Abercrombie & Fitch membukukan penjualan rekor kuartal ketiga, naik 11%, dan menaikkan proyeksi tahunan; saham melonjak 20%",
         "Penjualan bersih naik 11% menjadi US$1,4 miliar, kuartal ke-16 berturut-turut dengan pertumbuhan, dan penjualan sebanding naik 6%. Laba per saham naik 62% menjadi US$3,82, termasuk sekitar US$0,40 dari pengembalian bea masuk, dan proyeksi tahunan dinaikkan menjadi pertumbuhan penjualan sekitar 6% dan laba per saham US$13,70–13,90."),
 'BZ': ("Kanzhun (BOSS Zhipin) menaikkan pendapatan dan laba disesuaikan 12%, mencatat rugi akuntansi atas investasi, dan menyiapkan pembelian kembali saham US$500 juta",
        "Pendapatan naik 11,7% menjadi 2,42 miliar yuan (US$360 juta) dan pengguna aktif bulanan naik 14% menjadi 73 juta. Penurunan nilai sebuah investasi menghasilkan rugi bersih 249 juta yuan, tetapi laba bersih disesuaikan naik 12,3% menjadi 1,07 miliar yuan. Dewan menyetujui program pembelian kembali saham baru senilai US$500 juta."),
 'IESC': ("IES Holdings menaikkan pendapatan 55% dari proyek pusat data, merampungkan akuisisi DBM Global, dan menambah US$350 juta untuk pembelian kembali saham",
          "Pendapatan kuartal keempat naik 55% menjadi US$1,39 miliar dan laba operasi naik dua kali lipat menjadi US$217 juta; laba per saham disesuaikan US$4,07 dibanding US$1,88. Sepanjang tahun fiskal 2026 pendapatan tumbuh 33% menjadi US$4,48 miliar, dan nilai kontrak mencapai rekor US$4,96 miliar sebelum tambahan US$2,6 miliar dari DBM Global."),
 'URBN': ("Urban Outfitters membukukan penjualan rekor dan laba US$1,54 per saham, tetapi perlambatan Anthropologie menekan saham 10%",
          "Penjualan bersih naik 8,9% ke rekor US$1,67 miliar dan laba per saham naik 20% menjadi US$1,54. Free People memimpin dengan pertumbuhan sebanding 8,5% dan layanan sewa Nuuly tumbuh 28%, sementara penjualan sebanding Anthropologie hanya naik 1,7% dengan diskon yang lebih besar."),
 'VIPS': ("Pendapatan dan pelanggan Vipshop menyusut karena konsumsi di Tiongkok tetap lemah; perusahaan membagikan dividen khusus US$338 juta",
          "Pendapatan turun sekitar 5% menjadi 20,4 miliar yuan (US$3,0 miliar) dan pelanggan aktif turun menjadi 38,3 juta dari 40,1 juta. Laba bersih disesuaikan turun menjadi 1,3 miliar yuan atau US$0,39 per ADS, dan Vipshop memproyeksikan pendapatan kuartal keempat turun 5–10%."),
 'AMTM': ("Amentum menaikkan laba per saham disesuaikan 13%, memangkas utang, dan mengumumkan pembelian kembali saham pertamanya senilai US$500 juta; saham melonjak 20%",
          "Pendapatan kuartal keempat turun 8% menjadi US$3,62 miliar, terutama karena kuartal tahun lalu lebih panjang satu minggu, sementara laba per saham disesuaikan naik 13% menjadi US$0,71 dan arus kas bebas naik 42% menjadi US$370 juta. Untuk tahun fiskal 2027 Amentum memproyeksikan laba per saham disesuaikan US$2,50–2,70."),
 'DY': ("Dycom menaikkan pendapatan 42% ke rekor US$2,06 miliar dan nilai kontrak 57%, tetapi sahamnya turun 18% karena proyeksi yang lebih lemah",
        "Pendapatan naik 41,6%, atau 11,2% secara organik, dan laba per saham disesuaikan naik 33% menjadi US$5,23, di atas batas atas proyeksi. Nilai kontrak mencapai rekor US$12,9 miliar, tetapi proyeksi laba per saham disesuaikan kuartal keempat sebesar US$2,48–2,78 dan margin yang lebih rendah di bisnis telekomunikasi membebani saham."),
}
L['vi'] = {
 'SYM': ("Symbotic tăng doanh thu 26% lên 778 triệu USD và có năm đầu tiên trọn vẹn có lãi",
         "Doanh thu tăng 26% và lãi ròng đạt 55 triệu USD, so với khoản lỗ 9 triệu USD một năm trước. Năm tài chính 2026 doanh thu tăng 25% lên 2,8 tỷ USD với lãi ròng 133 triệu USD; Symbotic dự báo doanh thu quý I từ 805 đến 825 triệu USD."),
 'J': ("Jacobs tăng giá trị hợp đồng tồn đọng 24% lên 28,7 tỷ USD, vượt dự báo lợi nhuận của chính mình và dự kiến tăng trưởng hai chữ số năm 2027",
       "Doanh thu gộp tăng 49% lên 4,7 tỷ USD, chủ yếu nhờ các chi phí chuyển sang khách hàng; doanh thu ròng điều chỉnh, thước đo sát hơn với công việc của chính Jacobs, tăng 15,7% lên 2,6 tỷ USD. Lợi nhuận điều chỉnh trên mỗi cổ phiếu tăng 26% lên 2,20 USD và dự báo năm 2027 là 8,05–8,45 USD."),
 'BURL': ("Doanh số Burlington tăng 8% nhưng doanh số so sánh chỉ tăng 1% sau tháng 10 ấm áp; dự báo quý IV bị hạ",
          "Doanh số tăng 8% lên 2,93 tỷ USD, chủ yếu nhờ cửa hàng mới, trong khi doanh số so sánh chỉ tăng 1%. Lợi nhuận điều chỉnh trên mỗi cổ phiếu 1,73 USD vượt dự báo của công ty, nhưng dự báo quý IV bị hạ 0,20 USD mỗi cổ phiếu do chi phí vận chuyển và nhiên liệu tăng; dự báo cả năm là 11,70–11,80 USD."),
 'DKS': ("Dick’s nâng dự báo cả năm nhờ doanh số so sánh mảng chính tăng 2,6% và Foot Locker nhích dương; cổ phiếu tăng vọt 15%",
         "Doanh số ròng tăng 23% lên 5,13 tỷ USD khi Foot Locker được hợp nhất trọn quý. Doanh số so sánh tăng 2,6% ở Dick’s và 0,5% ở Foot Locker, lợi nhuận điều chỉnh trên mỗi cổ phiếu đạt 1,94 USD và dự báo cả năm được nâng lên 11,45–12,30 USD. Công ty mua lại 903 triệu USD cổ phiếu trong quý."),
 'SJM': ("Lợi nhuận điều chỉnh trên mỗi cổ phiếu của Smucker tăng vọt 52% lên 3,20 USD khi lãi mảng cà phê gần gấp đôi; dự báo cả năm được nâng",
         "Doanh số ròng giảm 2% xuống 2,28 tỷ USD do giá cà phê và đồ ăn vặt cho chó thấp hơn, nhưng lợi nhuận điều chỉnh trên mỗi cổ phiếu tăng 52% lên 3,20 USD, gồm 0,22 USD từ tiền hoàn thuế nhập khẩu, và lãi mảng cà phê gần gấp đôi. Dự báo lợi nhuận điều chỉnh trên mỗi cổ phiếu năm tài chính 2027 được nâng lên 10,80–11,20 USD."),
 'BJ': ("BJ’s tăng doanh số so sánh 13,5% nhờ giá xăng cao hơn và lãi 1,73 USD mỗi cổ phiếu, được đẩy lên bởi khoản hòa giải 240 triệu USD",
        "Tổng doanh thu tăng 17,5% lên 6,28 tỷ USD và doanh số so sánh không tính xăng tăng 4,1%, với số hội viên kỷ lục. Lợi nhuận 1,73 USD mỗi cổ phiếu gồm khoản lợi ích ròng khoảng 240 triệu USD từ vụ hòa giải kiện phí thẻ, được bù trừ một phần bởi 95 triệu USD chi phí liên quan; dự báo lợi nhuận điều chỉnh cả năm được nâng lên 5,10–5,30 USD."),
 'NTNX': ("Nutanix vượt mọi mục tiêu với mức tăng 15% nhưng công bố tổng giám đốc sẽ rời ghế; cổ phiếu giảm 15%",
          "Doanh thu và ARR đều tăng 15% lên 772 triệu USD và 2,63 tỷ USD, biên lợi nhuận hoạt động điều chỉnh vọt lên 32,1%. Cùng ngày Nutanix cho biết Rajiv Ramaswami sẽ rời vị trí khi có người kế nhiệm, và cổ phiếu giảm 15,2%."),
 'LI': ("Li Auto thu hẹp lỗ, biên lợi nhuận gộp hồi phục lên 16,7% và dòng tiền tự do dương trở lại; cổ phiếu tăng 11%",
        "Doanh thu tăng 5,4% lên 28,8 tỷ nhân dân tệ (4,3 tỷ USD) với 99.964 xe được giao, tăng 7,2%. Biên lợi nhuận gộp hồi phục lên 16,7% từ 11,0% ở quý II, lỗ ròng thu hẹp còn 310 triệu nhân dân tệ và dòng tiền tự do dương 2,0 tỷ nhân dân tệ. Li Auto dự báo doanh thu quý IV tăng 10–15%."),
 'FRO': ("Frontline lãi điều chỉnh 2,38 USD mỗi cổ phiếu và cho biết lượng tàu chở dầu đã ký cho quý IV cao nhất lịch sử",
         "Lợi nhuận đạt 641 triệu USD, tức 2,88 USD mỗi cổ phiếu, gồm khoản lãi 111 triệu USD từ bán tàu; lợi nhuận điều chỉnh 531 triệu USD, tức 2,38 USD mỗi cổ phiếu, được chia hết thành cổ tức. Công ty đã ký 68% số ngày giao ngay của tàu siêu lớn cho quý IV với giá khoảng 562.600 USD mỗi ngày, gần gấp bốn lần mức của quý III."),
 'SMTC': ("Semtech tăng doanh thu 58% lên mức kỷ lục 423 triệu USD nhờ nhu cầu trung tâm dữ liệu AI, nhưng cổ phiếu giảm 17%",
          "Doanh số tăng 58% và biên lợi nhuận hoạt động điều chỉnh đạt kỷ lục 33,0%, đưa lợi nhuận điều chỉnh trên mỗi cổ phiếu lên 1,17 USD từ 0,48 USD. Semtech dự báo doanh số quý IV đạt 480 triệu USD và lợi nhuận điều chỉnh 1,33 USD mỗi cổ phiếu, nhưng cổ phiếu vẫn giảm 17% giữa đợt bán tháo cổ phiếu phần cứng AI."),
 'ANF': ("Abercrombie & Fitch đạt doanh số kỷ lục quý III, tăng 11%, và nâng dự báo cả năm; cổ phiếu tăng vọt 20%",
         "Doanh số ròng tăng 11% lên 1,4 tỷ USD, quý tăng trưởng thứ 16 liên tiếp, với doanh số so sánh tăng 6%. Lợi nhuận trên mỗi cổ phiếu tăng 62% lên 3,82 USD, gồm khoảng 0,40 USD từ hoàn thuế nhập khẩu, và dự báo cả năm được nâng lên mức tăng doanh số khoảng 6% và lợi nhuận 13,70–13,90 USD mỗi cổ phiếu."),
 'BZ': ("Kanzhun (BOSS Zhipin) tăng doanh thu và lợi nhuận điều chỉnh 12%, ghi lỗ kế toán từ một khoản đầu tư và chuẩn bị mua lại 500 triệu USD cổ phiếu",
        "Doanh thu tăng 11,7% lên 2,42 tỷ nhân dân tệ (360 triệu USD) và người dùng hoạt động hằng tháng tăng 14% lên 73 triệu. Giá trị một khoản đầu tư giảm khiến công ty lỗ ròng 249 triệu nhân dân tệ, nhưng lợi nhuận ròng điều chỉnh tăng 12,3% lên 1,07 tỷ nhân dân tệ. Hội đồng quản trị duyệt chương trình mua lại cổ phiếu mới trị giá 500 triệu USD."),
 'IESC': ("IES Holdings tăng doanh thu 55% nhờ các dự án trung tâm dữ liệu, hoàn tất thương vụ DBM Global và bổ sung 350 triệu USD cho mua lại cổ phiếu",
          "Doanh thu quý IV tăng 55% lên 1,39 tỷ USD và lợi nhuận hoạt động tăng gấp đôi lên 217 triệu USD; lợi nhuận điều chỉnh trên mỗi cổ phiếu đạt 4,07 USD so với 1,88 USD. Năm tài chính 2026 doanh thu tăng 33% lên 4,48 tỷ USD, và giá trị hợp đồng tồn đọng đạt kỷ lục 4,96 tỷ USD, chưa tính 2,6 tỷ USD từ DBM Global."),
 'URBN': ("Urban Outfitters đạt doanh số kỷ lục và lãi 1,54 USD mỗi cổ phiếu, nhưng Anthropologie chậm lại khiến cổ phiếu giảm 10%",
          "Doanh số ròng tăng 8,9% lên mức kỷ lục 1,67 tỷ USD và lợi nhuận trên mỗi cổ phiếu tăng 20% lên 1,54 USD. Free People dẫn đầu với doanh số so sánh tăng 8,5% và dịch vụ cho thuê Nuuly tăng 28%, trong khi doanh số so sánh của Anthropologie chỉ tăng 1,7% kèm giảm giá nhiều hơn."),
 'VIPS': ("Doanh thu và khách hàng của Vipshop thu hẹp do tiêu dùng Trung Quốc vẫn yếu; công ty chi cổ tức đặc biệt 338 triệu USD",
          "Doanh thu giảm khoảng 5% xuống 20,4 tỷ nhân dân tệ (3,0 tỷ USD) và số khách hàng hoạt động giảm xuống 38,3 triệu từ 40,1 triệu. Lợi nhuận ròng điều chỉnh giảm còn 1,3 tỷ nhân dân tệ, tức 0,39 USD mỗi ADS, và Vipshop dự báo doanh thu quý IV giảm 5–10%."),
 'AMTM': ("Amentum tăng lợi nhuận điều chỉnh trên mỗi cổ phiếu 13%, giảm nợ và công bố chương trình mua lại cổ phiếu đầu tiên trị giá 500 triệu USD; cổ phiếu tăng vọt 20%",
          "Doanh thu quý IV giảm 8% xuống 3,62 tỷ USD, chủ yếu vì quý cùng kỳ năm trước dài hơn một tuần, trong khi lợi nhuận điều chỉnh trên mỗi cổ phiếu tăng 13% lên 0,71 USD và dòng tiền tự do tăng 42% lên 370 triệu USD. Cho năm tài chính 2027, Amentum dự báo lợi nhuận điều chỉnh 2,50–2,70 USD mỗi cổ phiếu."),
 'DY': ("Dycom tăng doanh thu 42% lên mức kỷ lục 2,06 tỷ USD và hợp đồng tồn đọng 57%, nhưng cổ phiếu giảm 18% vì triển vọng yếu hơn",
        "Doanh thu tăng 41,6%, tăng 11,2% theo cơ sở tự thân, và lợi nhuận điều chỉnh trên mỗi cổ phiếu tăng 33% lên 5,23 USD, vượt mức cao nhất của dự báo. Hợp đồng tồn đọng đạt kỷ lục 12,9 tỷ USD, nhưng dự báo lợi nhuận điều chỉnh quý IV 2,48–2,78 USD mỗi cổ phiếu và biên lợi nhuận thấp hơn ở mảng viễn thông đã kéo cổ phiếu xuống."),
}
L['fa'] = {
 'SYM': ("سیمبوتیک درآمدش را 26% بالا برد و به 778 میلیون دلار رساند و نخستین سال کامل سودده خود را ثبت کرد",
         "درآمد 26% رشد کرد و سود خالص 55 میلیون دلار بود، در برابر 9 میلیون دلار زیان یک سال پیش. در سال مالی 2026 درآمد با 25% رشد به 2.8 میلیارد دلار و سود خالص به 133 میلیون دلار رسید؛ شرکت برای فصل اول درآمد 805 تا 825 میلیون دلار پیش‌بینی می‌کند."),
 'J': ("جیکوبز سفارش‌های انجام‌نشده را 24% افزایش داد و به 28.7 میلیارد دلار رساند، از پیش‌بینی سود خودش جلو زد و برای 2027 رشد دورقمی پیش‌بینی کرد",
       "درآمد ناخالص، بیشتر به خاطر هزینه‌هایی که به مشتریان منتقل می‌شود، 49% رشد کرد و به 4.7 میلیارد دلار رسید؛ درآمد خالص تعدیل‌شده که کار خود شرکت را بهتر نشان می‌دهد، 15.7% رشد کرد و 2.6 میلیارد دلار شد. سود تعدیل‌شده‌ی هر سهم 26% بالا رفت و به 2.20 دلار رسید و پیش‌بینی 2027 بین 8.05 و 8.45 دلار است."),
 'BURL': ("فروش برلینگتون 8% بیشتر شد اما فروش فروشگاه‌های مشابه پس از اکتبری گرم فقط 1% رشد کرد؛ پیش‌بینی فصل چهارم پایین آمد",
          "فروش، بیشتر به لطف فروشگاه‌های تازه، 8% رشد کرد و به 2.93 میلیارد دلار رسید، اما فروش فروشگاه‌های مشابه فقط 1% بالا رفت. سود تعدیل‌شده‌ی هر سهم 1.73 دلار از پیش‌بینی شرکت بیشتر بود، ولی پیش‌بینی فصل چهارم به خاطر گرانی حمل‌ونقل و سوخت 0.20 دلار برای هر سهم کم شد؛ پیش‌بینی کل سال 11.70 تا 11.80 دلار است."),
 'DKS': ("دیکس با رشد 2.6% فروش مشابه در کسب‌وکار اصلی و بهبود جزئی فوت‌لاکر پیش‌بینی سالانه را بالا برد؛ سهم 15% جهش کرد",
         "با احتساب فوت‌لاکر در کل فصل، فروش خالص 23% رشد کرد و به 5.13 میلیارد دلار رسید. فروش مشابه در دیکس 2.6% و در فوت‌لاکر 0.5% بالا رفت، سود تعدیل‌شده‌ی هر سهم 1.94 دلار بود و پیش‌بینی سالانه به 11.45 تا 12.30 دلار رسید. شرکت در این فصل 903 میلیون دلار سهام بازخرید کرد."),
 'SJM': ("سود تعدیل‌شده‌ی هر سهم اسماکر با تقریباً دو برابر شدن سود قهوه 52% جهش کرد و به 3.20 دلار رسید؛ پیش‌بینی سالانه بالا رفت",
         "فروش خالص به دلیل ارزان‌تر شدن قهوه و تشویقی‌های سگ 2% کم شد و به 2.28 میلیارد دلار رسید، اما سود تعدیل‌شده‌ی هر سهم با احتساب 0.22 دلار بازپرداخت تعرفه 52% بالا رفت و به 3.20 دلار رسید و سود بخش قهوه تقریباً دو برابر شد. پیش‌بینی سود تعدیل‌شده‌ی هر سهم سال مالی 2027 به 10.80 تا 11.20 دلار رسید."),
 'BJ': ("بی‌جیز با گران‌تر شدن بنزین فروش مشابه را 13.5% بالا برد و با کمک یک توافق حقوقی 240 میلیون دلاری 1.73 دلار سود برای هر سهم ساخت",
        "کل درآمد 17.5% رشد کرد و به 6.28 میلیارد دلار رسید و فروش مشابه بدون بنزین 4.1% بیشتر شد و تعداد اعضا رکورد زد. سود 1.73 دلاری هر سهم شامل حدود 240 میلیون دلار سود خالص از توافق در دعوای کارمزد کارت‌های بانکی است که 95 میلیون دلار هزینه‌ی مرتبط بخشی از آن را جبران کرد؛ پیش‌بینی سود تعدیل‌شده‌ی سالانه به 5.10 تا 5.30 دلار رسید."),
 'NTNX': ("نوتانیکس با رشد 15% از همه‌ی اهدافش جلو زد اما کناره‌گیری مدیرعاملش را اعلام کرد؛ سهم 15% افت کرد",
          "درآمد و درآمد تکرارشونده‌ی سالانه هر دو 15% رشد کردند و به 772 میلیون دلار و 2.63 میلیارد دلار رسیدند و حاشیه‌ی عملیاتی تعدیل‌شده به 32.1% جهش کرد. شرکت همان روز اعلام کرد راجیو راماسوامی پس از انتخاب جانشین کنار می‌رود و سهم 15.2% افت کرد."),
 'LI': ("لی‌آتو زیانش را کم کرد، حاشیه‌ی ناخالص به 16.7% برگشت و جریان نقدی آزاد مثبت شد؛ سهم 11% بالا رفت",
        "درآمد با 99,964 خودروی تحویلی (7.2% بیشتر) 5.4% رشد کرد و به 28.8 میلیارد یوان (4.3 میلیارد دلار) رسید. حاشیه‌ی ناخالص از 11.0% در فصل دوم به 16.7% برگشت، زیان خالص به 310 میلیون یوان کاهش یافت و جریان نقدی آزاد 2.0 میلیارد یوان مثبت بود. شرکت برای فصل چهارم 10 تا 15% رشد درآمد پیش‌بینی می‌کند."),
 'FRO': ("فرانت‌لاین 2.38 دلار سود تعدیل‌شده برای هر سهم ساخت و گفت قراردادهای نفتکش فصل چهارم بالاترین رقم تاریخ شرکت است",
         "سود 641 میلیون دلار یا 2.88 دلار برای هر سهم بود که 111 میلیون دلار سود فروش کشتی را در بر دارد؛ سود تعدیل‌شده‌ی 531 میلیون دلاری، یعنی 2.38 دلار برای هر سهم، کامل به‌صورت سود نقدی پرداخت می‌شود. شرکت 68% روزهای بازار آزاد نفتکش‌های غول‌پیکرش در فصل چهارم را با نرخ روزانه حدود 562,600 دلار بسته است؛ نزدیک چهار برابر نرخ فصل سوم."),
 'SMTC': ("سمتک با تقاضای مراکز داده‌ی هوش مصنوعی درآمدش را 58% بالا برد و به رکورد 423 میلیون دلار رساند، اما سهمش 17% افت کرد",
          "فروش 58% رشد کرد و حاشیه‌ی عملیاتی تعدیل‌شده به رکورد 33.0% رسید و سود تعدیل‌شده‌ی هر سهم از 0.48 به 1.17 دلار بالا رفت. شرکت برای فصل چهارم 480 میلیون دلار فروش و 1.33 دلار سود تعدیل‌شده‌ی هر سهم پیش‌بینی می‌کند، اما سهم در موج فروش سهام سخت‌افزار هوش مصنوعی 17% افت کرد."),
 'ANF': ("ابرکرامبی اند فیچ در فصل سوم با 11% رشد رکورد فروش زد و پیش‌بینی سالانه را بالا برد؛ سهم 20% جهش کرد",
         "فروش خالص در شانزدهمین فصل پیاپی رشد، 11% بیشتر شد و به 1.4 میلیارد دلار رسید و فروش مشابه 6% بالا رفت. سود هر سهم با احتساب حدود 0.40 دلار بازپرداخت تعرفه 62% رشد کرد و به 3.82 دلار رسید و پیش‌بینی سالانه به رشد حدود 6% فروش و سود 13.70 تا 13.90 دلار برای هر سهم رسید."),
 'BZ': ("کانژون (باس جی‌پین) درآمد و سود تعدیل‌شده را 12% بالا برد، روی یک سرمایه‌گذاری زیان حسابداری ثبت کرد و 500 میلیون دلار بازخرید سهام تصویب کرد",
        "درآمد 11.7% رشد کرد و به 2.42 میلیارد یوان (360 میلیون دلار) رسید و کاربران فعال ماهانه 14% بیشتر شدند و به 73 میلیون رسیدند. افت ارزش یک سهم سرمایه‌گذاری‌شده به 249 میلیون یوان زیان خالص انجامید، اما سود خالص تعدیل‌شده 12.3% بالا رفت و به 1.07 میلیارد یوان رسید. هیئت‌مدیره برنامه‌ی تازه‌ی بازخرید 500 میلیون دلاری سهام را تصویب کرد."),
 'IESC': ("آی‌ئی‌اس هولدینگز با پروژه‌های مرکز داده درآمدش را 55% بالا برد، خرید دی‌بی‌ام گلوبال را نهایی کرد و 350 میلیون دلار به بازخرید سهام افزود",
          "درآمد فصل چهارم 55% رشد کرد و به 1.39 میلیارد دلار رسید و سود عملیاتی دو برابر شد و به 217 میلیون دلار رسید؛ سود تعدیل‌شده‌ی هر سهم 4.07 دلار بود در برابر 1.88 دلار. در سال مالی 2026 درآمد 33% رشد کرد و به 4.48 میلیارد دلار رسید و سفارش‌های انجام‌نشده، بدون 2.6 میلیارد دلار دی‌بی‌ام گلوبال، به رکورد 4.96 میلیارد دلار رسید."),
 'URBN': ("اربن اوتفیترز رکورد فروش و 1.54 دلار سود برای هر سهم ثبت کرد، اما کندی آنتروپولوژی سهم را 10% پایین آورد",
          "فروش خالص 8.9% رشد کرد و به رکورد 1.67 میلیارد دلار رسید و سود هر سهم 20% بالا رفت و 1.54 دلار شد. فری‌پیپل با 8.5% رشد فروش مشابه پیشتاز بود و سرویس اجاره‌ی لباس نوولی 28% رشد کرد، در حالی که فروش مشابه آنتروپولوژی با تخفیف‌های بیشتر فقط 1.7% بالا رفت."),
 'VIPS': ("درآمد و مشتریان وی‌پی‌شاپ با ادامه‌ی ضعف مصرف در چین کم شد؛ شرکت 338 میلیون دلار سود نقدی ویژه می‌دهد",
          "درآمد حدود 5% کم شد و به 20.4 میلیارد یوان (3.0 میلیارد دلار) رسید و مشتریان فعال از 40.1 میلیون به 38.3 میلیون کاهش یافتند. سود خالص تعدیل‌شده به 1.3 میلیارد یوان، یعنی 0.39 دلار برای هر سهم سپرده‌ای، رسید و شرکت برای فصل چهارم 5 تا 10% کاهش درآمد پیش‌بینی می‌کند."),
 'AMTM': ("امنتوم سود تعدیل‌شده‌ی هر سهم را 13% بالا برد، بدهی را کم کرد و نخستین برنامه‌ی بازخرید 500 میلیون دلاری را اعلام کرد؛ سهم 20% جهش کرد",
          "درآمد فصل چهارم، بیشتر به این دلیل که فصل مشابه سال قبل یک هفته بیشتر داشت، 8% کم شد و به 3.62 میلیارد دلار رسید، اما سود تعدیل‌شده‌ی هر سهم 13% رشد کرد و به 0.71 دلار رسید و جریان نقدی آزاد 42% بالا رفت و 370 میلیون دلار شد. امنتوم برای سال مالی 2027 سود تعدیل‌شده‌ی 2.50 تا 2.70 دلار برای هر سهم پیش‌بینی می‌کند."),
 'DY': ("دایکام درآمدش را 42% بالا برد و به رکورد 2.06 میلیارد دلار رساند و سفارش‌ها 57% بیشتر شد، اما سهم با چشم‌انداز ضعیف‌تر 18% افت کرد",
        "درآمد 41.6% و بدون اثر خریدها 11.2% رشد کرد و سود تعدیل‌شده‌ی هر سهم 33% بالا رفت و با 5.23 دلار از سقف پیش‌بینی گذشت. سفارش‌های انجام‌نشده به رکورد 12.9 میلیارد دلار رسید، اما پیش‌بینی 2.48 تا 2.78 دلار سود تعدیل‌شده برای فصل چهارم و حاشیه‌ی کمتر در بخش مخابرات بر سهم فشار آورد."),
}
L['ar'] = {
 'SYM': ("سيمبوتيك ترفع إيراداتها 26% إلى 778 مليون دولار وتحقق أول سنة كاملة من الأرباح",
         "ارتفعت الإيرادات 26% وبلغ صافي الربح 55 مليون دولار مقابل خسارة 9 ملايين دولار قبل عام. وفي السنة المالية 2026 نمت الإيرادات 25% إلى 2.8 مليار دولار مع صافي ربح 133 مليون دولار، وتتوقع الشركة للربع الأول إيرادات بين 805 و825 مليون دولار."),
 'J': ("جيكوبز ترفع الطلبيات المتراكمة 24% إلى 28.7 مليار دولار وتتجاوز توقعاتها للأرباح وتتوقع نمواً بخانتين في 2027",
       "ارتفعت الإيرادات الإجمالية 49% إلى 4.7 مليار دولار، أساساً بفعل تكاليف تُحمَّل على العملاء؛ أما الإيرادات الصافية المعدّلة، وهي المقياس الأدق لعمل الشركة نفسها، فنمت 15.7% إلى 2.6 مليار دولار. وارتفعت ربحية السهم المعدّلة 26% إلى 2.20 دولار، وتتوقع الشركة لعام 2027 ما بين 8.05 و8.45 دولار."),
 'BURL': ("مبيعات بيرلينغتون ترتفع 8% لكن المبيعات المماثلة لا تنمو سوى 1% بعد أكتوبر دافئ، والشركة تخفض توقعات الربع الرابع",
          "ارتفعت المبيعات 8% إلى 2.93 مليار دولار بفضل المتاجر الجديدة أساساً، بينما نمت المبيعات المماثلة 1% فقط. وتجاوزت ربحية السهم المعدّلة البالغة 1.73 دولار توقعات الشركة، لكنها خفضت توقعات الربع الرابع 0.20 دولار للسهم بسبب ارتفاع تكاليف الشحن والوقود، وتتوقع للسنة كاملة ما بين 11.70 و11.80 دولار."),
 'DKS': ("ديكس ترفع توقعاتها السنوية مع نمو المبيعات المماثلة 2.6% في نشاطها الأساسي وتحسن طفيف في فوت لوكر، والسهم يقفز 15%",
         "ارتفع صافي المبيعات 23% إلى 5.13 مليار دولار مع احتساب فوت لوكر طوال الربع. ونمت المبيعات المماثلة 2.6% في ديكس و0.5% في فوت لوكر، وبلغت ربحية السهم المعدّلة 1.94 دولار، ورُفعت التوقعات السنوية إلى ما بين 11.45 و12.30 دولار. وأعادت الشركة شراء أسهم بقيمة 903 ملايين دولار في الربع."),
 'SJM': ("ربحية السهم المعدّلة لسماكر تقفز 52% إلى 3.20 دولار مع تضاعف أرباح القهوة تقريباً، والشركة ترفع توقعاتها السنوية",
         "تراجع صافي المبيعات 2% إلى 2.28 مليار دولار بسبب انخفاض أسعار القهوة ووجبات الكلاب الخفيفة، لكن ربحية السهم المعدّلة ارتفعت 52% إلى 3.20 دولار، منها 0.22 دولار من استردادات الرسوم الجمركية، وتضاعفت أرباح قطاع القهوة تقريباً. ورُفعت توقعات ربحية السهم المعدّلة للسنة المالية 2027 إلى ما بين 10.80 و11.20 دولار."),
 'BJ': ("بي جيز ترفع مبيعاتها المماثلة 13.5% مع غلاء البنزين وتربح 1.73 دولار للسهم بدعم تسوية قضائية بقيمة 240 مليون دولار",
        "نمت الإيرادات الإجمالية 17.5% إلى 6.28 مليار دولار، والمبيعات المماثلة دون البنزين 4.1%، مع عدد قياسي من الأعضاء. وتتضمن ربحية السهم البالغة 1.73 دولار منفعة صافية بنحو 240 مليون دولار من تسوية دعوى بشأن رسوم البطاقات، قابلتها جزئياً نفقات مرتبطة بقيمة 95 مليون دولار، ورُفعت توقعات ربحية السهم المعدّلة للسنة إلى ما بين 5.10 و5.30 دولار."),
 'NTNX': ("نوتانيكس تتجاوز كل أهدافها بنمو 15% لكنها تعلن رحيل رئيسها التنفيذي، والسهم يهبط 15%",
          "نمت الإيرادات والإيرادات السنوية المتكررة 15% لكل منهما إلى 772 مليون دولار و2.63 مليار دولار، وقفز الهامش التشغيلي المعدّل إلى 32.1%. وفي اليوم نفسه أعلنت الشركة أن راجيف راماسوامي سيتنحى بعد تعيين خلف له، فهبط السهم 15.2%."),
 'LI': ("لي أوتو تقلص خسارتها ويتعافى هامشها الإجمالي إلى 16.7% ويعود تدفقها النقدي الحر إلى الإيجاب، والسهم يرتفع 11%",
        "ارتفعت الإيرادات 5.4% إلى 28.8 مليار يوان (4.3 مليار دولار) مع تسليم 99,964 سيارة بزيادة 7.2%. وتعافى الهامش الإجمالي إلى 16.7% من 11.0% في الربع الثاني، وتقلصت الخسارة الصافية إلى 310 ملايين يوان، وجاء التدفق النقدي الحر إيجابياً عند 2.0 مليار يوان. وتتوقع الشركة نمو إيرادات الربع الرابع بين 10% و15%."),
 'FRO': ("فرونتلاين تحقق ربحاً معدّلاً قدره 2.38 دولار للسهم وتقول إن حجوزات ناقلاتها للربع الرابع هي الأعلى في تاريخها",
         "بلغ الربح 641 مليون دولار، أي 2.88 دولار للسهم، بما يشمل 111 مليون دولار من بيع سفن؛ أما الربح المعدّل البالغ 531 مليون دولار، أي 2.38 دولار للسهم، فسيُوزَّع كاملاً. وحجزت الشركة 68% من أيام السوق الفورية لناقلاتها العملاقة في الربع الرابع بنحو 562,600 دولار يومياً، أي قرابة أربعة أضعاف سعر الربع الثالث."),
 'SMTC': ("سيمتك ترفع إيراداتها 58% إلى مستوى قياسي قدره 423 مليون دولار بفضل طلب مراكز بيانات الذكاء الاصطناعي، لكن السهم يهبط 17%",
          "نمت المبيعات 58% وبلغ الهامش التشغيلي المعدّل مستوى قياسياً قدره 33.0%، فارتفعت ربحية السهم المعدّلة إلى 1.17 دولار من 0.48 دولار. وتتوقع الشركة للربع الرابع مبيعات بقيمة 480 مليون دولار وربحية معدّلة للسهم قدرها 1.33 دولار، غير أن السهم هبط 17% وسط موجة بيع في أسهم معدات الذكاء الاصطناعي."),
 'ANF': ("أبركرومبي آند فيتش تسجل مبيعات قياسية في الربع الثالث بنمو 11% وترفع توقعاتها السنوية، والسهم يقفز 20%",
         "نما صافي المبيعات 11% إلى 1.4 مليار دولار في الربع السادس عشر على التوالي من النمو، وارتفعت المبيعات المماثلة 6%. وارتفعت ربحية السهم 62% إلى 3.82 دولار، منها نحو 0.40 دولار من استردادات الرسوم الجمركية، ورُفعت التوقعات السنوية إلى نمو المبيعات بنحو 6% وربحية سهم بين 13.70 و13.90 دولار."),
 'BZ': ("كانجون (بوس جيبين) ترفع الإيرادات والربح المعدّل 12% وتسجل خسارة محاسبية على استثمار وتقر إعادة شراء أسهم بقيمة 500 مليون دولار",
        "نمت الإيرادات 11.7% إلى 2.42 مليار يوان (360 مليون دولار)، والمستخدمون النشطون شهرياً 14% إلى 73 مليوناً. وأدى تراجع قيمة حصة في شركة أخرى إلى خسارة صافية قدرها 249 مليون يوان، لكن صافي الربح المعدّل ارتفع 12.3% إلى 1.07 مليار يوان. وأقر مجلس الإدارة برنامجاً جديداً لإعادة شراء الأسهم بقيمة 500 مليون دولار."),
 'IESC': ("آي إي إس هولدينغز ترفع إيراداتها 55% بفضل مشاريع مراكز البيانات وتتم استحواذ دي بي إم غلوبال وتضيف 350 مليون دولار لإعادة الشراء",
          "ارتفعت إيرادات الربع الرابع 55% إلى 1.39 مليار دولار وتضاعف الربح التشغيلي إلى 217 مليون دولار، وبلغت ربحية السهم المعدّلة 4.07 دولار مقابل 1.88 دولار. وفي السنة المالية 2026 نمت الإيرادات 33% إلى 4.48 مليار دولار، وبلغت الطلبيات المتراكمة مستوى قياسياً قدره 4.96 مليار دولار قبل إضافة 2.6 مليار دولار من دي بي إم غلوبال."),
 'URBN': ("أوربان أوتفيترز تسجل مبيعات قياسية وربحاً قدره 1.54 دولار للسهم، لكن تباطؤ أنثروبولوجي يهبط بالسهم 10%",
          "نما صافي المبيعات 8.9% إلى مستوى قياسي قدره 1.67 مليار دولار، وربحية السهم 20% إلى 1.54 دولار. وتصدرت فري بيبول بنمو 8.5% في المبيعات المماثلة ونمت خدمة تأجير الملابس نولي 28%، بينما لم ترتفع المبيعات المماثلة لأنثروبولوجي سوى 1.7% مع تخفيضات أكبر."),
 'VIPS': ("إيرادات فيب شوب وعملاؤها يتراجعون مع استمرار ضعف الاستهلاك في الصين، والشركة توزع أرباحاً استثنائية بقيمة 338 مليون دولار",
          "تراجعت الإيرادات نحو 5% إلى 20.4 مليار يوان (3.0 مليار دولار)، وانخفض عدد العملاء النشطين إلى 38.3 مليون من 40.1 مليون. وتراجع صافي الربح المعدّل إلى 1.3 مليار يوان، أي 0.39 دولار لكل إيصال إيداع، وتتوقع الشركة تراجع إيرادات الربع الرابع بين 5% و10%."),
 'AMTM': ("أمنتوم ترفع ربحية السهم المعدّلة 13% وتخفض ديونها وتعلن أول برنامج لإعادة شراء الأسهم بقيمة 500 مليون دولار، والسهم يقفز 20%",
          "تراجعت إيرادات الربع الرابع 8% إلى 3.62 مليار دولار، أساساً لأن ربع العام الماضي كان أطول بأسبوع، بينما ارتفعت ربحية السهم المعدّلة 13% إلى 0.71 دولار والتدفق النقدي الحر 42% إلى 370 مليون دولار. وتتوقع الشركة للسنة المالية 2027 ربحية معدّلة للسهم بين 2.50 و2.70 دولار."),
 'DY': ("دايكوم ترفع إيراداتها 42% إلى مستوى قياسي قدره 2.06 مليار دولار والطلبيات المتراكمة 57%، لكن السهم يهبط 18% بسبب توقعات أضعف",
        "نمت الإيرادات 41.6%، و11.2% على الأساس العضوي، وارتفعت ربحية السهم المعدّلة 33% إلى 5.23 دولار متجاوزة الحد الأعلى للتوقعات. وبلغت الطلبيات المتراكمة مستوى قياسياً قدره 12.9 مليار دولار، لكن توقعات ربحية سهم معدّلة بين 2.48 و2.78 دولار للربع الرابع وتراجع الهوامش في نشاط الاتصالات ضغطا على السهم."),
}

FA_DIG = str.maketrans('0123456789%', '۰۱۲۳۴۵۶۷۸۹٪')
def fa_num(s):
    s = re.sub(r'(?<=\d),(?=\d{3})', '٬', s)
    return s.translate(FA_DIG)

if __name__ == '__main__':
    SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for lang, notes in L.items():
        assert set(notes) == set(D), lang
        p = os.path.join(SD, 'content', 'i18n_notes', lang + '.json')
        doc = json.load(io.open(p, encoding='utf-8'))
        for t, (h, tk) in notes.items():
            assert 20 < len(h) < 200 and len(tk) > 80, (lang, t)
            if lang == 'fa':
                h, tk = fa_num(h), fa_num(tk)
            if lang in ('fa', 'ar'):
                assert not re.search(r'[A-Za-z]|حلال|حرام|شرع', h + tk), (lang, t)
            doc.setdefault('earn', {})[t] = {'d': D[t], 'headline': h, 'takeaway': tk}
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, len(doc['earn']))
