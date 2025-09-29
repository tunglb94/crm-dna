from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

# --- DANH SÁCH CÁC LỰA CHỌN (CHOICES) GIỮ NGUYÊN ---
TINH_THANH_CHOICES = [
    ('hanoi', 'Hà Nội'), ('hcm', 'Hồ Chí Minh'), ('haiphong', 'Hải Phòng'), ('danang', 'Đà Nẵng'),
    ('cantho', 'Cần Thơ'), ('angiang', 'An Giang'), ('baria_vungtau', 'Bà Rịa - Vũng Tàu'),
    ('baclieu', 'Bạc Liêu'), ('backan', 'Bắc Kạn'), ('bacgiang', 'Bắc Giang'), ('bacninh', 'Bắc Ninh'),
    ('bentre', 'Bến Tre'), ('binhduong', 'Bình Dương'), ('binhdinh', 'Bình Định'),
    ('binhphuoc', 'Bình Phước'), ('binhthuan', 'Bình Thuận'), ('camau', 'Cà Mau'), ('caobang', 'Cao Bằng'),
    ('daklak', 'Đắk Lắk'), ('daknong', 'Đắk Nông'), ('dienbien', 'Điện Biên'), ('dongnai', 'Đồng Nai'),
    ('dongthap', 'Đồng Tháp'), ('gialai', 'Gia Lai'), ('hagiang', 'Hà Giang'), ('hanam', 'Hà Nam'),
    ('hatinh', 'Hà Tĩnh'), ('haiduong', 'Hải Dương'), ('haugiang', 'Hậu Giang'), ('hoabinh', 'Hòa Bình'),
    ('hungyen', 'Hưng Yên'), ('khanhhoa', 'Khánh Hòa'), ('kiengiang', 'Kiên Giang'), ('kontum', 'Kon Tum'),
    ('laichau', 'Lai Châu'), ('lamdong', 'Lâm Đồng'), ('langson', 'Lạng Sơn'), ('laocai', 'Lào Cai'),
    ('longan', 'Long An'), ('namdinh', 'Nam Định'), ('nghean', 'Nghệ An'), ('ninhbinh', 'Ninh Bình'),
    ('ninhthuan', 'Ninh Thuận'), ('phutho', 'Phú Thọ'), ('phuyen', 'Phú Yên'), ('quangbinh', 'Quảng Bình'),
    ('quangnam', 'Quảng Nam'), ('quangngai', 'Quảng Ngãi'), ('quangninh', 'Quảng Ninh'),
    ('quangtri', 'Quảng Trị'), ('soctrang', 'Sóc Trăng'), ('sonla', 'Sơn La'), ('tayninh', 'Tây Ninh'),
    ('thaibinh', 'Thái Bình'), ('thainguyen', 'Thái Nguyên'), ('thanhhoa', 'Thanh Hóa'),
    ('thuathienhue', 'Thừa Thiên Huế'), ('tiengiang', 'Tiền Giang'), ('travinh', 'Trà Vinh'),
    ('tuyenquang', 'Tuyên Quang'), ('vinhlong', 'Vĩnh Long'), ('vinhphuc', 'Vĩnh Phúc'),
    ('yenbai', 'Yên Bái')
]

BENH_LY_CHOICES = [
    ('thoai_hoa_khop_goi', 'Thoái hoá khớp gối'),
    ('thoat_vi_dia_dem_that_lung', 'Thoát vị đĩa đệm cột sống thắt lưng'),
    ('thoat_vi_dia_dem_co', 'Thoát vị đĩa đệm cột sống cổ'),
    ('dau_vai_gay', 'Đau vai gáy'),
    ('viem_khop_dang_thap', 'Viêm khớp dạng thấp'),
    ('gout', 'Gout (Gút)'),
    ('khac', 'Bệnh lý khác (ghi chú ở dưới)')
]

class KhachHang(models.Model):
    # --- TOÀN BỘ CLASS KHACHHANG CỦA BẠN GIỮ NGUYÊN ---
    class NguonKhach(models.TextChoices):
        FACEBOOK = 'Facebook', 'Facebook'
        ZALO = 'Zalo', 'Zalo'
        GOOGLE = 'Google', 'Google'
        VANGLAI = 'Vãng lai', 'Vãng lai'
        GIOITHIEU = 'Giới thiệu', 'Bạn giới thiệu'
    class KetQuaGoi(models.TextChoices):
        DA_HEN = 'Đã hẹn', 'Đã hẹn'
        KHONG_NGHE_MAY = 'Không nghe máy', 'Không nghe máy'
        THUE_BAO = 'Thuê bao', 'Thuê bao'
        DANG_SUY_NGHI = 'Đang suy nghĩ', 'Đang suy nghĩ'
        SAI_SO = 'Sai số', 'Sai số'
        KHONG_NHU_CAU = 'Không có nhu cầu', 'Không có nhu cầu'
    class GioiTinh(models.TextChoices):
        NAM = 'Nam', 'Nam'
        NU = 'Nữ', 'Nữ'
        KHAC = 'Khác', 'Khác'
    ho_ten = models.CharField(max_length=200, verbose_name="Họ và tên")
    so_dien_thoai = models.CharField(max_length=15, verbose_name="Số điện thoại")
    tuoi = models.IntegerField(null=True, blank=True, verbose_name="Tuổi")
    gioi_tinh = models.CharField(max_length=10, choices=GioiTinh.choices, blank=True, verbose_name="Giới tính")
    tinh_thanh = models.CharField(max_length=50, choices=TINH_THANH_CHOICES, verbose_name="Tỉnh/Thành phố", null=True, blank=True)
    dia_chi_chi_tiet = models.TextField(verbose_name="Địa chỉ chi tiết (Số nhà, đường...)", blank=True)
    benh_ly_chinh = models.CharField(max_length=100, choices=BENH_LY_CHOICES, verbose_name="Bệnh lý chính", null=True, blank=True)
    benh_ly_chi_tiet = models.TextField(verbose_name="Chi tiết bệnh lý (Nếu chọn 'Khác')", blank=True)
    nguon = models.CharField(max_length=50, choices=NguonKhach.choices, verbose_name="Nguồn khách", null=True, blank=True)
    ket_qua = models.CharField(max_length=50, choices=KetQuaGoi.choices, blank=True, verbose_name="Kết quả")
    thoi_gian_nhap = models.DateTimeField(default=timezone.now, verbose_name="Thời gian nhập")
    thoi_gian_goi = models.DateTimeField(null=True, blank=True, verbose_name="Thời gian gọi")
    nhan_vien_nhap = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='khach_hang_da_nhap', verbose_name="Nhân viên nhập")
    nhan_vien_goi = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='khach_hang_da_goi', verbose_name="Nhân viên gọi")

    class Meta:
        verbose_name = "Khách hàng"
        verbose_name_plural = "Khách hàng"

    @property
    def thoi_gian_cho(self):
        if self.thoi_gian_goi and self.thoi_gian_nhap:
            return self.thoi_gian_goi - self.thoi_gian_nhap
        return None
    def __str__(self):
        return self.ho_ten

# --- THÊM CÁC MODEL MỚI CHO TÍNH NĂNG BÁN HÀNG ---
class NhanVienTuVan(models.Model):
    ho_ten = models.CharField(max_length=200, verbose_name="Họ và tên")

    def __str__(self):
        return self.ho_ten
    class Meta:
        verbose_name = "Nhân viên tư vấn"
        verbose_name_plural = "Nhân viên tư vấn"


class BacSiTuVan(models.Model):
    ho_ten = models.CharField(max_length=200, verbose_name="Họ và tên")

    def __str__(self):
        return self.ho_ten
    class Meta:
        verbose_name = "Bác sĩ tư vấn"
        verbose_name_plural = "Bác sĩ tư vấn"


class LieuTrinh(models.Model):
    ten_lieu_trinh = models.CharField(max_length=200, verbose_name="Tên liệu trình")
    gia_tien = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name="Giá tiền")


    def __str__(self):
        return self.ten_lieu_trinh
    class Meta:
        verbose_name = "Liệu trình"
        verbose_name_plural = "Liệu trình"


class BanHang(models.Model):
    class KetQuaBanHang(models.TextChoices):
        MUA = 'Mua', 'Mua'
        KHONG_MUA = 'Không mua', 'Không mua'
        
    khach_hang = models.ForeignKey(KhachHang, on_delete=models.CASCADE, verbose_name="Khách hàng")
    nhan_vien_tu_van = models.ForeignKey(NhanVienTuVan, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Nhân viên tư vấn")
    bac_si_tu_van = models.ForeignKey(BacSiTuVan, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Bác sĩ tư vấn")
    lieu_trinh = models.ForeignKey(LieuTrinh, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Liệu trình thực hiện")
    gia_lieu_trinh = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="Giá tiền liệu trình", null=True, blank=True)
    ket_qua = models.CharField(max_length=20, choices=KetQuaBanHang.choices, verbose_name="Kết quả", default=KetQuaBanHang.MUA)
    ngay_ban = models.DateTimeField(default=timezone.now, verbose_name="Ngày bán")

    def __str__(self):
        return f"Đơn hàng của {self.khach_hang.ho_ten}"
    class Meta:
        verbose_name = "Bán hàng"
        verbose_name_plural = "Bán hàng"


# --- CÁC MODEL "ẢO" CHO CÁC TÍNH NĂNG KHÁC ---
class KhachHangPortrait(KhachHang):
    class Meta:
        proxy = True
        verbose_name = "Chân dung khách hàng"
        verbose_name_plural = "Chân dung khách hàng"

class DanhGiaSale(KhachHang):
    class Meta:
        proxy = True
        verbose_name = "Đánh giá Sale"
        verbose_name_plural = "Đánh giá Sale"

class DanhGiaTelesale(KhachHang):
    class Meta:
        proxy = True
        verbose_name = "Đánh giá Telesale"
        verbose_name_plural = "Đánh giá Telesale"

class ThongKeDoanhSo(BanHang):
    class Meta:
        proxy = True
        verbose_name = "Thống kê Doanh số"
        verbose_name_plural = "Thống kê Doanh số"