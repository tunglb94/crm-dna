from django import forms
from .models import BanHang, KhachHang

class BanHangForm(forms.ModelForm):
    so_dien_thoai = forms.CharField(label="Số điện thoại khách hàng", max_length=15, required=True)

    class Meta:
        model = BanHang
        fields = ['so_dien_thoai', 'nhan_vien_tu_van', 'bac_si_tu_van', 'lieu_trinh', 'gia_lieu_trinh', 'ket_qua']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['gia_lieu_trinh'].widget.attrs.update({'readonly': 'readonly'})


    def clean(self):
        cleaned_data = super().clean()
        so_dien_thoai = cleaned_data.get("so_dien_thoai")
        try:
            khach_hang = KhachHang.objects.get(so_dien_thoai=so_dien_thoai)
            self.instance.khach_hang = khach_hang
        except KhachHang.DoesNotExist:
            raise forms.ValidationError("Không tìm thấy khách hàng với số điện thoại này.")
        
        # Nếu kết quả là "Không mua", giá tiền sẽ là 0
        if cleaned_data.get('ket_qua') == BanHang.KetQuaBanHang.KHONG_MUA:
            cleaned_data['gia_lieu_trinh'] = 0
            
        return cleaned_data