from django.contrib import admin
from django.shortcuts import render, redirect
from django.urls import path
from django.http import JsonResponse
from .models import (
    KhachHang, KhachHangPortrait, BanHang, DanhGiaSale, DanhGiaTelesale,
    TINH_THANH_CHOICES, BENH_LY_CHOICES, NhanVienTuVan, BacSiTuVan, LieuTrinh,
    ThongKeDoanhSo
)
from django.utils import timezone
from django.utils.html import format_html
from django.db.models import Count, Sum, Q
from datetime import datetime, timedelta
from .forms import BanHangForm
from decimal import Decimal # <-- THÊM DÒNG NÀY

# --- ĐĂNG KÝ CÁC MODEL MỚI ---
admin.site.register(NhanVienTuVan)
admin.site.register(BacSiTuVan)
admin.site.register(LieuTrinh)

# --- LỚP ADMIN CHO KHACHHANG (Giữ nguyên) ---
@admin.register(KhachHang)
class KhachHangAdmin(admin.ModelAdmin):
    # ... (Nội dung không đổi)
    list_display = (
        'ho_ten', 'so_dien_thoai', 'tuoi', 'gioi_tinh', 'tinh_thanh',
        'trang_thai_goi', 'nhan_vien_nhap', 'thoi_gian_cho_hien_thi',
        'nhan_vien_goi', 'ket_qua',
    )
    list_filter = (
        'tinh_thanh', 'gioi_tinh', 'benh_ly_chinh', 'nguon',
        'nhan_vien_nhap', 'nhan_vien_goi', 'ket_qua',
    )
    search_fields = ('ho_ten', 'so_dien_thoai')
    exclude = ('nhan_vien_nhap', 'nhan_vien_goi', 'thoi_gian_goi')
    readonly_fields = ('thoi_gian_nhap', 'thoi_gian_cho_hien_thi')

    @admin.display(description="Trạng thái")
    def trang_thai_goi(self, obj):
        if obj.thoi_gian_goi:
            return format_html('<span style="color: green;">● Đã gọi</span>')
        return format_html('<span style="color: red;">● Chưa gọi</span>')

    @admin.display(description="Thời gian chờ")
    def thoi_gian_cho_hien_thi(self, obj):
        if cho := obj.thoi_gian_cho:
            cho = cho - timezone.timedelta(microseconds=cho.microseconds)
            return cho
        return "---"

    def save_model(self, request, obj, form, change):
        if not change:
            obj.nhan_vien_nhap = request.user
        if 'ket_qua' in form.changed_data and not obj.thoi_gian_goi:
            if obj.ket_qua:
                obj.nhan_vien_goi = request.user
                obj.thoi_gian_goi = timezone.now()
        super().save_model(request, obj, form, change)

# --- LỚP ADMIN CHO TRANG BÁO CÁO "CHÂN DUNG KHÁCH HÀNG" (Giữ nguyên) ---
@admin.register(KhachHangPortrait)
class KhachHangPortraitAdmin(admin.ModelAdmin):
    # ... (Nội dung không đổi)
    def get_stats_for_period(self, queryset):
        tinh_thanh_map = {key: value for key, value in TINH_THANH_CHOICES}
        location = {
            item['tinh_thanh']: {'total': item['total'], 'display': tinh_thanh_map.get(item['tinh_thanh'])}
            for item in queryset.values('tinh_thanh').annotate(total=Count('id'))
        }
        gender = {item['gioi_tinh']: {'total': item['total']} for item in queryset.values('gioi_tinh').annotate(total=Count('id'))}
        benh_ly_map = {key: value for key, value in BENH_LY_CHOICES}
        benh_ly = {
            item['benh_ly_chinh']: {'total': item['total'], 'display': benh_ly_map.get(item['benh_ly_chinh'])}
            for item in queryset.values('benh_ly_chinh').annotate(total=Count('id'))
        }
        source = {item['nguon']: {'total': item['total']} for item in queryset.values('nguon').annotate(total=Count('id'))}
        from django.db.models import Case, When, Value, CharField
        age = {
            item['age_group']: {'total': item['total']}
            for item in queryset.annotate(
                age_group=Case(
                    When(tuoi__gte=70, then=Value('Trên 70')),
                    When(tuoi__gte=50, then=Value('50-70')),
                    When(tuoi__gte=31, then=Value('31-49')),
                    When(tuoi__gte=19, then=Value('19-30')),
                    When(tuoi__gte=0, then=Value('0-18')),
                    default=Value('Không rõ'), output_field=CharField()
                )
            ).values('age_group').annotate(total=Count('id'))
        }
        result = {item['ket_qua']: {'total': item['total']} for item in queryset.values('ket_qua').annotate(total=Count('id'))}
        return {'total_customers': queryset.count(), 'location': location, 'gender': gender, 'benh_ly': benh_ly, 'source': source, 'age': age, 'result': result}

    def merge_stats(self, stats1, stats2):
        all_keys = set(stats1.keys()) | set(stats2.keys())
        merged = {}
        for key in all_keys:
            merged[key] = {
                'display': (stats1.get(key) or stats2.get(key) or {}).get('display', key),
                'period1': stats1.get(key, {}).get('total', 0),
                'period2': stats2.get(key, {}).get('total', 0),
            }
        return dict(sorted(merged.items(), key=lambda item: item[1]['period1'] + item[1]['period2'], reverse=True))

    def changelist_view(self, request, extra_context=None):
        today = datetime.now().date()
        start_date_1_str = request.GET.get('start_date_1')
        end_date_1_str = request.GET.get('end_date_1')
        start_date_1 = datetime.strptime(start_date_1_str, '%Y-%m-%d').date() if start_date_1_str else today - timedelta(days=7)
        end_date_1 = datetime.strptime(end_date_1_str, '%Y-%m-%d').date() if end_date_1_str else today
        queryset_1 = KhachHang.objects.filter(thoi_gian_nhap__date__range=(start_date_1, end_date_1))
        stats_period_1 = self.get_stats_for_period(queryset_1)
        start_date_2_str = request.GET.get('start_date_2')
        end_date_2_str = request.GET.get('end_date_2')
        stats_period_2 = None
        start_date_2 = None
        end_date_2 = None
        if start_date_2_str and end_date_2_str:
            start_date_2 = datetime.strptime(start_date_2_str, '%Y-%m-%d').date()
            end_date_2 = datetime.strptime(end_date_2_str, '%Y-%m-%d').date()
            queryset_2 = KhachHang.objects.filter(thoi_gian_nhap__date__range=(start_date_2, end_date_2))
            stats_period_2 = self.get_stats_for_period(queryset_2)
        if stats_period_2:
            all_stats = [
                {'title': 'Vị trí', 'data': self.merge_stats(stats_period_1['location'], stats_period_2['location'])},
                {'title': 'Bệnh lý', 'data': self.merge_stats(stats_period_1['benh_ly'], stats_period_2['benh_ly'])},
                {'title': 'Nguồn', 'data': self.merge_stats(stats_period_1['source'], stats_period_2['source'])},
                {'title': 'Giới tính', 'data': self.merge_stats(stats_period_1['gender'], stats_period_2['gender'])},
                {'title': 'Độ tuổi', 'data': self.merge_stats(stats_period_1['age'], stats_period_2['age'])},
                {'title': 'Kết quả gọi', 'data': self.merge_stats(stats_period_1['result'], stats_period_2['result'])},
            ]
        else:
            all_stats = [
                {'title': 'Vị trí', 'data': {k: {**v, 'period1': v['total'], 'display': v.get('display', k)} for k, v in sorted(stats_period_1['location'].items(), key=lambda item: item[1]['total'], reverse=True)}},
                {'title': 'Bệnh lý', 'data': {k: {**v, 'period1': v['total'], 'display': v.get('display', k)} for k, v in sorted(stats_period_1['benh_ly'].items(), key=lambda item: item[1]['total'], reverse=True)}},
                {'title': 'Nguồn', 'data': {k: {**v, 'period1': v['total'], 'display': k} for k, v in sorted(stats_period_1['source'].items(), key=lambda item: item[1]['total'], reverse=True)}},
                {'title': 'Giới tính', 'data': {k: {**v, 'period1': v['total'], 'display': k} for k, v in sorted(stats_period_1['gender'].items(), key=lambda item: item[1]['total'], reverse=True)}},
                {'title': 'Độ tuổi', 'data': {k: {**v, 'period1': v['total'], 'display': k} for k, v in sorted(stats_period_1['age'].items(), key=lambda item: item[0])}},
                {'title': 'Kết quả gọi', 'data': {k: {**v, 'period1': v['total'], 'display': k} for k, v in sorted(stats_period_1['result'].items(), key=lambda item: item[1]['total'], reverse=True)}},
            ]
        context = {'title': 'Chân dung khách hàng', 'has_comparison': bool(stats_period_2), 'start_date_1': start_date_1.strftime('%Y-%m-%d'), 'end_date_1': end_date_1.strftime('%Y-%m-%d'), 'start_date_2': start_date_2.strftime('%Y-%m-%d') if start_date_2 else '', 'end_date_2': end_date_2.strftime('%Y-%m-%d') if end_date_2 else '', 'total_customers_1': stats_period_1['total_customers'], 'total_customers_2': stats_period_2['total_customers'] if stats_period_2 else None, 'all_stats': all_stats, **self.admin_site.each_context(request)}
        return render(request, "admin/customer_portrait.html", context)

# --- LỚP ADMIN CHO TÍNH NĂNG BÁN HÀNG (Giữ nguyên) ---
@admin.register(BanHang)
class BanHangAdmin(admin.ModelAdmin):
    # ... (Nội dung không đổi)
    list_display = ('khach_hang', 'nhan_vien_tu_van', 'bac_si_tu_van', 'lieu_trinh', 'gia_lieu_trinh', 'ket_qua', 'ngay_ban')
    list_filter = ('nhan_vien_tu_van', 'bac_si_tu_van', 'lieu_trinh', 'ket_qua', 'ngay_ban')
    search_fields = ('khach_hang__ho_ten', 'khach_hang__so_dien_thoai')
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('add/', self.admin_site.admin_view(self.add_view), name='banhang_add'),
        ]
        return custom_urls + urls

    def add_view(self, request):
        if request.method == 'POST':
            form = BanHangForm(request.POST)
            if form.is_valid():
                form.save()
                self.message_user(request, "Đã lưu đơn hàng thành công.")
                return redirect('admin:quanly_banhang_changelist')
        else:
            form = BanHangForm()

        context = {
            **self.admin_site.each_context(request),
            'title': 'Thêm đơn hàng',
            'form': form,
            'opts': self.model._meta,
            'has_view_permission': self.has_view_permission(request),
        }
        return render(request, "admin/ban_hang.html", context)


# --- LỚP ADMIN CHO ĐÁNH GIÁ SALE (ĐÃ CẬP NHẬT LOGIC TÍNH TOÁN) ---
@admin.register(DanhGiaSale)
class DanhGiaSaleAdmin(admin.ModelAdmin):
    def changelist_view(self, request, extra_context=None):
        today = datetime.now().date()
        
        start_date_str = request.GET.get('start_date')
        end_date_str = request.GET.get('end_date')

        if start_date_str and end_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        else:
            start_date = today - timedelta(days=30)
            end_date = today

        sales_queryset = BanHang.objects.filter(ngay_ban__date__range=(start_date, end_date))

        sale_stats_query = sales_queryset.values('nhan_vien_tu_van__ho_ten').annotate(
            total_customers=Count('id'),
            customers_purchased=Count('id', filter=Q(ket_qua=BanHang.KetQuaBanHang.MUA)),
            customers_not_purchased=Count('id', filter=Q(ket_qua=BanHang.KetQuaBanHang.KHONG_MUA)),
            total_revenue=Sum('gia_lieu_trinh', filter=Q(ket_qua=BanHang.KetQuaBanHang.MUA))
        ).order_by('-total_revenue')

        sale_stats = []
        for stat in sale_stats_query:
            purchased = stat['customers_purchased']
            total_cust = stat['total_customers']
            revenue = stat['total_revenue'] or Decimal(0)
            
            # --- THAY ĐỔI QUAN TRỌNG: LÀM TRÒN SỐ ---
            avg_order_value = (revenue / purchased).quantize(Decimal('1')) if purchased > 0 else Decimal(0)
            
            closing_rate = (purchased / total_cust * 100) if total_cust > 0 else 0
            
            sale_stats.append({
                'name': stat['nhan_vien_tu_van__ho_ten'] or "Chưa có",
                'total_customers': total_cust,
                'customers_purchased': purchased,
                'customers_not_purchased': stat['customers_not_purchased'],
                'total_revenue': revenue,
                'avg_order_value': avg_order_value,
                'closing_rate': f"{closing_rate:.2f}%"
            })


        context = {
            **self.admin_site.each_context(request),
            'title': 'Đánh giá hiệu suất nhân viên Sale',
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d'),
            'sale_stats': sale_stats,
        }
        return render(request, "admin/danh_gia_sale.html", context)


@admin.register(DanhGiaTelesale)
class DanhGiaTelesaleAdmin(admin.ModelAdmin):
    # ... (Nội dung không đổi)
    def changelist_view(self, request, extra_context=None):
        context = {
            **self.admin_site.each_context(request),
            'title': 'Đánh giá Telesale'
        }
        return render(request, "admin/placeholder_page.html", context)


# --- LỚP ADMIN CHO THỐNG KÊ DOANH SỐ (Giữ nguyên) ---
@admin.register(ThongKeDoanhSo)
class ThongKeDoanhSoAdmin(admin.ModelAdmin):
    # ... (Nội dung không đổi)
    def changelist_view(self, request, extra_context=None):
        today = datetime.now().date()
        
        start_date_str = request.GET.get('start_date')
        end_date_str = request.GET.get('end_date')

        if start_date_str and end_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        else:
            start_date = today - timedelta(days=7)
            end_date = today

        sales_queryset = BanHang.objects.filter(ngay_ban__date__range=(start_date, end_date))

        tong_quan = sales_queryset.filter(ket_qua=BanHang.KetQuaBanHang.MUA).aggregate(
            total_revenue=Sum('gia_lieu_trinh'),
            total_services=Count('id')
        )
        
        ket_qua_stats = sales_queryset.values('ket_qua').annotate(
            count=Count('id')
        ).order_by('ket_qua')


        revenue_by_source = sales_queryset.filter(ket_qua=BanHang.KetQuaBanHang.MUA).values('khach_hang__nguon').annotate(
            total_revenue=Sum('gia_lieu_trinh'),
            count=Count('id')
        ).order_by('-total_revenue')

        revenue_by_doctor = sales_queryset.filter(ket_qua=BanHang.KetQuaBanHang.MUA).values('bac_si_tu_van__ho_ten').annotate(
            total_revenue=Sum('gia_lieu_trinh'),
            count=Count('id')
        ).order_by('-total_revenue')
        
        revenue_by_consultant = sales_queryset.filter(ket_qua=BanHang.KetQuaBanHang.MUA).values('nhan_vien_tu_van__ho_ten').annotate(
            total_revenue=Sum('gia_lieu_trinh'),
            count=Count('id')
        ).order_by('-total_revenue')

        context = {
            **self.admin_site.each_context(request),
            'title': 'Thống kê Doanh số',
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d'),
            'tong_quan': tong_quan,
            'ket_qua_stats': ket_qua_stats,
            'revenue_by_source': revenue_by_source,
            'revenue_by_doctor': revenue_by_doctor,
            'revenue_by_consultant': revenue_by_consultant,
        }
        return render(request, "admin/thong_ke_doanh_so.html", context)