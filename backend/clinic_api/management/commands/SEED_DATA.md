# Dữ liệu mẫu để phát triển

Sau khi cấu hình `.env`, tạo database MySQL và cài thư viện trong môi trường ảo,
chạy từ thư mục `backend`:

```powershell
python manage.py migrate
python manage.py seed_data
```

Để tạo thêm tài khoản lễ tân thử nghiệm, dùng:

```powershell
python manage.py seed_data --include-receptionist
```

Tài khoản mới `demo_reception` thuộc nhóm `Receptionist`, mật khẩu `ClinicDemo2026!`.
Đăng nhập sẽ mở `/reception/dashboard`. Không cấp quyền quản trị cho tài khoản này.

Mặc định lệnh chỉ hoạt động khi `DEBUG=True`; cấu hình Docker demo có
`ALLOW_DEMO_SEED=True` để cho phép seed khi tắt trang debug.
Lệnh mặc định không tạo lịch hẹn hay tài khoản quản trị.

Để khởi tạo đầy đủ dữ liệu demo (được Docker tự chạy):

```powershell
python manage.py seed_data --include-receptionist --include-admin --include-scenarios
```

`--include-admin` tạo `demo_admin` nếu chưa có và không nâng quyền tài khoản
trùng tên đã tồn tại. `--include-scenarios` thêm `demo_history`, `demo_checkin`,
lịch sắp tới, lịch đã check-in, bệnh án/thuốc giả lập, lịch hủy và không đến khám.
Ngày mẫu tính theo lúc khởi tạo, chạy lại giữ nguyên ngày, dữ liệu và mật khẩu đã sửa.
Tài khoản `demo_history` cùng giao dịch đánh dấu bộ lịch mẫu đã khởi tạo;
không xóa tài khoản này riêng lẻ để cố reset seed. Nếu dữ liệu/tài khoản xung đột,
lệnh báo lỗi và rollback, không tự chiếm dụng hoặc ghi đè dữ liệu có sẵn.

| Tài khoản được tạo nếu chưa có dữ liệu tương ứng | Hồ sơ | Chuyên khoa |
| --- | --- | --- |
| `dr.jane` | Jane Doe | Ngoại khoa |
| `dr.marcus` | Marcus Reed | Nội khoa |
| `dr.sofia` | Sofia Kim | Ngoại khoa |
| `dr.tran` | Trần | Nội khoa |
| `demo_patient` | Demo Patient | Bệnh nhân thử nghiệm |

Mật khẩu cho **tài khoản mới**: `ClinicDemo2026!`. Đây là mật khẩu công khai dành
cho môi trường phát triển; không dùng các tài khoản này trên website thật.
Đăng nhập frontend bằng `demo_patient` để thử đặt lịch.

Chạy lại không đổi thông tin hoặc mật khẩu đã tồn tại. Bác sĩ được đối chiếu trước
theo tài khoản, sau đó theo tên và chuyên khoa. Nếu hồ sơ bác sĩ đã tồn tại nhưng
chưa có tài khoản, lệnh giữ nguyên và không tự gắn tài khoản. Nếu dữ liệu khớp không
rõ ràng hoặc tên tài khoản bị chiếm, lệnh báo lỗi và hoàn tác toàn bộ lần seed đó.

Dữ liệu chỉ gồm tên và chuyên khoa mẫu, không sao chép mật khẩu, số điện thoại,
địa chỉ hay thông tin bệnh nhân từ database của người phát triển.
