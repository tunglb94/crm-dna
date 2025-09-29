from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from .models import KhachHang, LieuTrinh

# Hàm này sẽ xử lý và hiển thị trang "Chân dung khách hàng"
@staff_member_required
def customer_portrait_view(request):
    # Trong các bước tiếp theo, chúng ta sẽ thêm logic tính toán vào đây
    context = {
        'title': 'Chân dung khách hàng'
    }
    return render(request, 'admin/customer_portrait.html', context)

@staff_member_required
def get_customer_info(request):
    so_dien_thoai = request.GET.get('so_dien_thoai')
    try:
        customer = KhachHang.objects.get(so_dien_thoai=so_dien_thoai)
        data = {
            'ho_ten': customer.ho_ten,
            'tuoi': customer.tuoi,
            'dia_chi': customer.dia_chi_chi_tiet
        }
        return JsonResponse(data)
    except KhachHang.DoesNotExist:
        return JsonResponse({'error': 'Không tìm thấy khách hàng'}, status=404)

@staff_member_required
def get_lieu_trinh_price(request):
    lieu_trinh_id = request.GET.get('id')
    try:
        lieu_trinh = LieuTrinh.objects.get(id=lieu_trinh_id)
        return JsonResponse({'gia_tien': lieu_trinh.gia_tien})
    except LieuTrinh.DoesNotExist:
        return JsonResponse({'error': 'Không tìm thấy liệu trình'}, status=404)