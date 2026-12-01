# Clinic Portal

Website phòng khám với frontend React/Vite và backend Django REST Framework,
đăng nhập bằng JWT, lưu dữ liệu trong MySQL.

Chức năng đang có: đăng nhập, xem bác sĩ, đặt/hủy lịch khám, xem lịch hẹn,
cập nhật hồ sơ bệnh nhân và mời bệnh nhân thiết lập mật khẩu qua email.

## Chạy nhanh bằng Docker Desktop (demo cho giảng viên)

Cài và mở **Docker Desktop**, chọn Linux containers và chờ Docker Engine chạy.
Sau khi clone repository, tại thư mục gốc có `compose.yaml`, chạy:

```powershell
docker compose up --build -d
docker compose ps -a
```

Lần đầu cần Internet để tải image và thư viện. Không cần cài Python, Node.js hoặc
MySQL trên máy, không cần tạo `.env`. Truy cập:

- Website: **http://localhost:8080**
- Django Admin: **http://localhost:8080/admin/**

Đường dẫn giao diện được thống nhất theo vai trò:

| Giao diện | Đường dẫn |
| --- | --- |
| Bệnh nhân | `/patient/dashboard` |
| Bác sĩ | `/doctor/dashboard` |
| Lễ tân | `/reception/dashboard` |
| Django Admin | `/admin/` |
| Lịch hẹn bệnh nhân (trang độc lập) | `/patient/my-appointments` |

Sau đăng nhập, hệ thống tự điều hướng theo vai trò. Các link cũ `/dashboard`,
`/reception` và `/my-appointments` tự chuyển sang đường dẫn mới, giữ query/hash.
`/login` và `/set-password` vẫn là các trang dùng chung. Các mục sidebar hiện
tiếp tục đổi nội dung bên trong dashboard; không phải mỗi mục đều có URL riêng.

| Vai trò | Tài khoản | Mật khẩu ban đầu |
| --- | --- | --- |
| Bệnh nhân có bệnh án mẫu | `demo_patient` | `ClinicDemo2026!` |
| Bác sĩ có bệnh nhân đang chờ | `dr.jane` | `ClinicDemo2026!` |
| Bác sĩ có bệnh án mẫu | `dr.marcus` | `ClinicDemo2026!` |
| Bác sĩ khác | `dr.sofia`, `dr.tran` | `ClinicDemo2026!` |
| Lễ tân | `demo_reception` | `ClinicDemo2026!` |
| Quản trị viên (đăng nhập `/admin/`) | `demo_admin` | `ClinicDemo2026!` |
| Bệnh nhân mẫu bổ sung | `demo_history`, `demo_checkin` | `ClinicDemo2026!` |

Compose tự chờ MySQL sẵn sàng, chạy migrations, tạo dữ liệu demo, thu thập
static files cho Django Admin, rồi khởi động backend, frontend và tác vụ
kiểm tra lịch quá hạn. Container `setup` hoàn tất với trạng thái `Exited (0)` là bình thường.
Các tài khoản/mật khẩu công khai này chỉ dành cho bản demo trên máy cá nhân;
cổng web được giới hạn ở loopback, MySQL không mở cổng ra máy host.

Dữ liệu ban đầu gồm hai chuyên khoa, bốn bác sĩ, một lịch sắp tới của
`demo_patient`, một bệnh nhân đang chờ bác sĩ Jane, một lịch để thử check-in,
một bệnh án/thuốc hoàn toàn giả lập, cùng lịch đã hủy và không đến khám.
Ngày được tính theo lần khởi tạo đầu tiên. Lịch thử check-in ở khung tương lai
trong hôm nay nếu còn, nếu hết giờ thì đặt vào ngày mai; lễ tân cần chọn đúng ngày.
Dữ liệu thuốc ghi rõ chỉ phục vụ demo, không phải hướng dẫn điều trị.

**Seed chạy lại không đổi mật khẩu, ngày hẹn, trạng thái đã sửa và không tạo lại
lịch đã xóa.** Vì vậy, sau nhiều ngày, lịch mẫu có thể đã quá hạn; đây là dữ liệu
được giữ nguyên, không phải hệ thống tự tạo lịch mới mỗi lần khởi động.

Database nằm trong volume `clinic-demo_mysql-data`, tách khỏi MySQL đang cài trên máy.
File `.env` cá nhân và database cá nhân không được copy/mount vào container.
SMTP cho Docker được cấu hình riêng bằng `.env.docker` (không đưa lên Git).
Frontend gọi API cùng origin qua Nginx (`/api/`); địa chỉ backend nội bộ là `backend:8000`.

Đăng ký bệnh nhân trong bản Docker mặc định **không gửi email thật**.
Xem link thiết lập mật khẩu trong log:

```powershell
docker compose logs --tail=100 backend
```

Link dùng `http://localhost:8080`; mở trên máy đang chạy Docker.
Không chia sẻ log chứa token. Để xử lý lời mời còn chờ, có thể chạy:

```powershell
docker compose exec backend python manage.py send_account_invitations
```

### Gửi email thật trong Docker

Người clone cần cấu hình tài khoản gửi một lần trên máy của mình. Source chỉ chứa
file mẫu; không có mật khẩu SMTP dùng chung được đưa lên Git. Cần Docker Compose
v2.24.0 trở lên để hỗ trợ file cấu hình tùy chọn (Docker Desktop hiện hành đã tích hợp).

Tại thư mục gốc, sao chép file mẫu:

```powershell
Copy-Item .env.docker.example .env.docker
```

Mở `.env.docker`, thay hai địa chỉ Gmail bằng tài khoản gửi thực tế,
và điền **mật khẩu ứng dụng Google**, không dùng mật khẩu đăng nhập Gmail:

```dotenv
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-clinic@gmail.com
EMAIL_HOST_PASSWORD="your-google-app-password"
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL="Clinic <your-clinic@gmail.com>"
FRONTEND_URL=http://localhost:8080
```

Với Gmail, bật Xác minh 2 bước rồi tạo mật khẩu tại
[Google App Passwords](https://myaccount.google.com/apppasswords).
Giữ `.env.docker` trên máy riêng; không chia sẻ mật khẩu trong README, screenshot,
log hoặc PR. Nếu dùng dịch vụ SMTP khác, điền host, cổng và thông tin xác thực
tương ứng; cấu hình hiện hỗ trợ STARTTLS (thường cổng 587).

Áp dụng cấu hình:

```powershell
docker compose up --build -d
```

Lệnh trên tạo lại container khi môi trường thay đổi, giữ nguyên database.
Chỉ `docker compose restart` không nạp lại giá trị từ file mới.
Đăng ký bệnh nhân mới với email nhận thật hoặc bấm **Gửi lại lời mời**
(đợi ít nhất 60 giây giữa các lần gửi). Kiểm tra hộp thư và thư rác.
Nếu gửi thất bại, tài khoản vẫn tồn tại để thử lại; trạng thái gửi có trên danh sách bệnh nhân.

File `.env.docker` được nạp vào container lúc chạy, không được đóng gói trong image.
Khi không có file này, Docker tiếp tục dùng console email như bản demo ban đầu.
Muốn quay về console, đặt `EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend`
trong file và chạy lại `docker compose up -d`.
Link vẫn dùng localhost:8080, vì vậy thử mở trên máy chạy Docker; email gửi thật
không tự làm website truy cập được từ thiết bị khác.

### Dừng và chạy lại Docker

Các thao tác vận hành:

```powershell
# Xem lỗi khởi tạo hoặc dịch vụ
docker compose logs --tail=100 setup backend expiry web db

# Dừng và xóa container/network, giữ nguyên dữ liệu
docker compose down

# Chạy lại sau khi dừng
docker compose up --build -d
```

Chỉ khi muốn **xóa toàn bộ dữ liệu của bản Docker demo** và tạo mới từ đầu:

```powershell
docker compose down --volumes
docker compose up --build -d
```

Lệnh `--volumes` xóa cả dữ liệu đã thao tác trong demo, không dùng khi cần giữ lại.
Nếu cổng 8080 bị chiếm, dừng ứng dụng đang dùng cổng đó trước khi chạy.
Đây là cấu hình demo local với Gunicorn/Nginx, không phải cấu hình triển khai công khai
(chưa có HTTPS, quản lý secret production hoặc backup vận hành).

Các mục dưới đây là hướng dẫn chạy thủ công ngoài Docker; thay `.env` cá nhân
không thay đổi cấu hình Docker. Dùng `.env.docker` cho SMTP của Docker.

## Bệnh nhân tự thiết lập mật khẩu qua email

Lễ tân vào **Patient Registration**, nhập email thay cho mật khẩu ban đầu.
Email bắt buộc với tài khoản mới và không được trùng email đã sử dụng (không phân biệt hoa thường).
Tài khoản mới chưa thể đăng nhập cho đến khi bệnh nhân thiết lập mật khẩu.
Tài khoản cũ và các tài khoản mẫu giữ nguyên mật khẩu, không tự tạo lời mời.

Sau khi cập nhật code, kích hoạt môi trường ảo và chạy `python manage.py migrate` trong `backend`.
Khi chưa cấu hình SMTP, mặc định hệ thống dùng **console email backend**: không gửi email thật.
Đăng ký bệnh nhân rồi xem terminal đang chạy Django, mở link `/set-password?invitation=...&token=...`
được in trong phần nội dung email. Nhập mật khẩu mới, xác nhận rồi đăng nhập bằng tên đăng nhập đã tạo.
Không chia sẻ link hoặc log chứa link: người có link có thể thiết lập mật khẩu tài khoản đó.

Link có hiệu lực **24 giờ**, chỉ dùng một lần. Gửi lại lời mời vô hiệu link cũ;
lễ tân phải chờ ít nhất **60 giây** giữa các lần gửi. Danh sách bệnh nhân có email,
trạng thái thiết lập mật khẩu và nút **Gửi lại lời mời** cho tài khoản chưa hoàn tất.
Đây là luồng thiết lập lần đầu; chưa phải chức năng quên mật khẩu cho tài khoản đang sử dụng.

Để gửi email thật, bổ sung cấu hình dưới đây vào `.env` (xem mẫu trong `.env.example`):

```dotenv
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=your-smtp-host
EMAIL_PORT=587
EMAIL_HOST_USER=your-smtp-user
EMAIL_HOST_PASSWORD="your-smtp-secret"
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL="Clinic <your-verified-sender@example.com>"
FRONTEND_URL=http://localhost:5173
```

Dùng thông tin SMTP và địa chỉ người gửi đã được dịch vụ email cho phép. Khi deploy,
đổi `FRONTEND_URL` thành địa chỉ HTTPS của frontend và khởi động lại Django sau khi sửa cấu hình.
Giữ thông tin SMTP trong `.env`, không commit. Demo localhost chỉ mở được trên máy đang chạy frontend;
để bệnh nhân mở bằng thiết bị khác, cần địa chỉ frontend họ truy cập được.

Tài khoản và lời mời được lưu trước khi gửi email. Gửi lỗi không xóa tài khoản;
lễ tân nhận cảnh báo và có thể gửi lại. Lời mời còn chờ do tiến trình bị dừng được lưu trong database.
Có thể xử lý hàng đợi bằng các lệnh sau tại `backend`:

```powershell
python manage.py send_account_invitations
python manage.py send_account_invitations --retry-failed
```

Khi deploy, lên lịch chạy lệnh đầu định kỳ để xử lý các yêu cầu còn chờ; lệnh thứ hai
thử lại các lần gửi lỗi đã quá 60 giây. Lần gửi bị gián đoạn được thu hồi sau 5 phút.
Database chỉ lưu bản băm token; email không chứa mật khẩu, bệnh án hoặc đơn thuốc.

## Cấu trúc giao diện frontend

```text
frontend/src/pages/
├── public/       # Trang chủ và đăng nhập
├── patient/      # Dashboard, bác sĩ, lịch hẹn và hồ sơ bệnh nhân
├── doctor/       # Dashboard, lịch khám, hồ sơ và form khám của bác sĩ
├── reception/    # Giao diện lễ tân
└── shared/       # Đặt lịch và Medical Records dùng chung giữa các vai trò
```

Các thành phần giao diện dùng lại nằm trong `frontend/src/components/`.

## Chuẩn bị

- Git.
- Python và pip. Môi trường của người phát triển hiện dùng Python 3.13.5.
- Node.js và npm. Môi trường của người phát triển hiện dùng Node.js 24.22.1.
- MySQL server đang chạy, cùng tài khoản có quyền tạo database và bảng.

Các phiên bản trên mô tả môi trường hiện tại; chưa xác nhận quy trình trên mọi
phiên bản hoặc hệ điều hành. Hướng dẫn dưới đây dùng Windows PowerShell.

## 1. Clone repository

```powershell
git clone https://github.com/nguyenminhvu1342006-debug/website.git
cd website
```

## 2. Tạo môi trường Python và cài thư viện

Chạy tại thư mục gốc `website`:

```powershell
python -m venv backend/venv
.\backend\venv\Scripts\Activate.ps1
python -m pip install -r requirement.txt
```

Tên file là `requirement.txt`. Cài thư viện sau khi kích hoạt venv để Django và
`python-dotenv` nằm trong cùng môi trường. Không cần cài thư viện npm ở thư mục gốc.

Nếu PowerShell chặn script kích hoạt, có thể dùng trực tiếp Python của venv:

```powershell
.\backend\venv\Scripts\python.exe -m pip install -r requirement.txt
```

Trong các bước backend tiếp theo, thay `python` bằng đường dẫn Python venv nếu
không kích hoạt môi trường.

## 3. Cấu hình `.env`

Tại thư mục gốc, sao chép file mẫu một lần:

```powershell
Copy-Item .env.example .env
```

Không chạy lại lệnh sao chép nếu đã có `.env` chứa cấu hình riêng.
Tạo secret key sau khi cài dependencies:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Mở `.env`, điền secret key vừa tạo và thông tin MySQL trên máy bạn:

```dotenv
DJANGO_SECRET_KEY='paste-your-generated-secret-key-here'
DJANGO_DEBUG=True
DB_NAME=clinic_management_db
DB_USER=root
DB_PASSWORD='your-local-mysql-password'
DB_HOST=localhost
DB_PORT=3306
```

Đặt secret key và mật khẩu trong dấu nháy để giữ các ký tự đặc biệt.
File `.env` nằm cạnh `requirement.txt`, không nằm trong thư mục `backend`.
`settings.py` tự nạp file này. Không commit `.env` hoặc mật khẩu thật lên Git;
chỉ chia sẻ `.env.example`.

## 4. Tạo database MySQL

Mở MySQL Workbench hoặc MySQL CLI bằng tài khoản của bạn và chạy:

```sql
CREATE DATABASE IF NOT EXISTS clinic_management_db
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Nếu chọn tên khác, cập nhật `DB_NAME` trong `.env`. Tài khoản `DB_USER` cần quyền
tạo/sửa bảng và đọc/ghi dữ liệu trong database này.

## 5. Tạo bảng và nạp dữ liệu mẫu

Trong terminal đã kích hoạt venv:

```powershell
cd backend
python manage.py migrate
python manage.py seed_data --include-receptionist
```

`migrate` tạo bảng từ migration có trong repository, không tạo database MySQL.
Thành viên mới không cần chạy `makemigrations` khi model chưa thay đổi.

`seed_data` tạo hai chuyên khoa và các hồ sơ sau:

| Tài khoản | Hồ sơ | Chuyên khoa |
| --- | --- | --- |
| `dr.jane` | Jane Doe | Ngoại khoa |
| `dr.marcus` | Marcus Reed | Nội khoa |
| `dr.sofia` | Sofia Kim | Ngoại khoa |
| `dr.tran` | Trần | Nội khoa |
| `demo_patient` | Demo Patient | Bệnh nhân thử nghiệm |
| `demo_reception` | Demo Reception | Lễ tân (nhóm Receptionist) |

Mật khẩu của các tài khoản **được tạo mới** là `ClinicDemo2026!`.
Dùng `demo_patient` để thử giao diện bệnh nhân.
`dr.jane` đăng nhập vào `/doctor/dashboard`; `demo_reception` vào `/reception/dashboard`.
Lệnh seed không có `--include-receptionist` vẫn chỉ tạo bác sĩ và bệnh nhân như trước.

Luồng thử: bệnh nhân đặt lịch → lễ tân xem lịch trong ngày và check-in → bác sĩ
thấy bệnh nhân chờ khám. Lễ tân chỉ được check-in lịch hôm nay ở trạng thái
`Confirmed`; sau check-in, bệnh nhân không thể hủy lịch đó. Khi bác sĩ hoàn tất
khám, bệnh án và đơn thuốc xuất hiện trong Medical Records của bệnh nhân.

Seed chỉ chạy khi `DJANGO_DEBUG=True`. Chạy lại không ghi đè hồ sơ hoặc mật khẩu
có sẵn và không tạo lịch hẹn. Trường hợp dữ liệu khớp không rõ ràng, lệnh báo lỗi
và hoàn tác lần chạy. Xem thêm [hướng dẫn seed](backend/clinic_api/management/commands/SEED_DATA.md).

Nếu cần truy cập Django Admin, tạo tài khoản quản trị riêng:

```powershell
python manage.py createsuperuser
```

## 6. Chạy backend

Từ thư mục `backend`, trong venv:

```powershell
python manage.py runserver 127.0.0.1:8000
```

- API: `http://127.0.0.1:8000/api/`
- Django Admin: `http://127.0.0.1:8000/admin/`

Giữ terminal này chạy. Django không phục vụ giao diện React tại trang `/`.

## 7. Chạy frontend

Mở terminal thứ hai tại thư mục gốc `website`:

```powershell
cd frontend
npm ci
npm run dev -- --port 5173 --strictPort
```

Mở `http://localhost:5173`, vào trang đăng nhập và dùng tài khoản bệnh nhân mẫu.
Phiên đăng nhập được lưu riêng cho từng tab bằng `sessionStorage`. Để thử cùng lúc
bệnh nhân, bác sĩ và lễ tân trên một trình duyệt, mở ba tab và đăng nhập tài khoản
tương ứng trong mỗi tab. Tải lại trang vẫn giữ phiên; đăng xuất ở một tab không
đăng xuất các tab khác. Sau khi cập nhật từ bản dùng `localStorage`, cần đăng nhập lại.
`--strictPort` giúp Vite báo lỗi nếu cổng 5173 bị chiếm thay vì tự chuyển sang
cổng chưa được CORS cho phép. Dừng tiến trình đang dùng cổng đó rồi chạy lại.

Frontend cấu hình base URL trong `frontend/src/api.js`. Backend hiện cho phép
CORS từ `http://localhost:5173` và `http://127.0.0.1:5173`.

## Khi pull thay đổi từ nhóm

Tại thư mục gốc, kích hoạt venv rồi chạy:

```powershell
git pull
python -m pip install -r requirement.txt
python backend/manage.py migrate
```

Nếu dependencies frontend thay đổi, chạy `npm ci` trong thư mục `frontend`.
Chỉ chạy lại seed khi cần bổ sung dữ liệu mẫu còn thiếu. Giữ nguyên `.env` riêng.

Mỗi thành viên dùng database riêng: migration đồng bộ cấu trúc, seed tạo dữ liệu
ban đầu. Lịch hẹn và thay đổi hồ sơ sau đó không tự đồng bộ giữa các máy.

## Lỗi thường gặp

| Lỗi | Cách xử lý |
| --- | --- |
| `No module named 'dotenv'` | Kích hoạt đúng `backend/venv`, chạy `python -m pip install -r requirement.txt`. |
| Thiếu `DJANGO_SECRET_KEY` hoặc `DB_NAME` | Kiểm tra `.env` ở thư mục gốc và điền đủ các biến trong `.env.example`. |
| MySQL `Access denied` | Kiểm tra tài khoản, mật khẩu và quyền database trong `.env`. |
| MySQL `Unknown database` | Tạo database ở bước 4, đối chiếu với `DB_NAME`. |
| Không kết nối MySQL | Kiểm tra MySQL server đang chạy và đúng `DB_HOST`/`DB_PORT`. |
| Thiếu bảng | Chạy `python manage.py migrate` trong thư mục `backend`. |
| Không đăng nhập được tài khoản mẫu | Chạy `seed_data` trên database đang dùng; seed không đặt lại mật khẩu tài khoản đã tồn tại. |
| Frontend báo network error | Kiểm tra backend đang chạy tại cổng 8000 và `frontend/src/api.js`. |
| Lỗi CORS | Dùng frontend ở cổng 5173 với một trong hai origin được cho phép ở trên. |
| Không cài được `mysqlclient` | Đọc lỗi pip; môi trường có thể cần công cụ build hoặc thư viện MySQL tương ứng với Python/hệ điều hành. |

## Phạm vi hiện tại

- Medical Records và Recent Visits lấy dữ liệu thật từ bệnh án đã hoàn tất.
- Frontend build bằng `npm run build`, kiểm tra mã bằng `npm run lint`.
- Đặt lịch dùng `doctor_id`, kiểm tra ngày/giờ ở server và dùng transaction/khóa
  hàng trên MySQL. Kiểm tra đồng thời đã xác nhận hai bệnh nhân không thể đặt cùng
  bác sĩ/khung giờ qua API. Sửa dữ liệu trực tiếp ngoài API không dùng cơ chế này.
- Các lệnh và tài khoản mẫu ở đây dành cho phát triển. Triển khai thật cần cấu hình
  riêng cho host, HTTPS, secret key, database và tắt DEBUG; không dùng tài khoản mẫu.
- Chưa xác nhận toàn bộ quy trình trên một bản clone sạch với MySQL trống.

## Luồng bệnh án và đơn thuốc

1. Lễ tân check-in lịch khám hôm nay.
2. Bác sĩ được phân công mở My Schedule → Khám bệnh, nhập chẩn đoán, lời dặn
   và đơn thuốc nếu cần. Mỗi thuốc phải có tên và liều lượng; có thể hoàn tất mà
   không kê thuốc.
3. Hoàn thành khám lưu bệnh án/thuốc trong cùng transaction và chuyển lịch sang
   `Completed`. Khóa hàng MySQL ngăn hai yêu cầu hoàn tất tạo trùng bệnh án.
4. Bác sĩ xem lại tại Medical Records; bệnh nhân xem Medical Records, Recent Visits
   hoặc nút Xem bệnh án trong lịch đã hoàn thành. Có tìm kiếm, lọc ngày/năm,
   nút Làm mới và in/lưu PDF qua hộp thoại in của trình duyệt.

Bệnh nhân chỉ đọc được bệnh án của chính mình. Lễ tân không có quyền đọc bệnh án.
Bác sĩ đọc bệnh án do mình lập; chỉ được đọc lịch sử của bác sĩ khác khi bệnh nhân
đã check-in hoặc đã khám với mình. Chỉ đặt lịch hoặc lịch đã hủy không cấp quyền
đọc tiền sử. Bệnh án đã hoàn tất là chỉ đọc qua API; chưa hỗ trợ chỉnh sửa/thu hồi.
Thông tin hồ sơ bệnh nhân và bác sĩ hiện hiển thị theo hồ sơ đang có, không phải
bản chụp thông tin tại thời điểm khám. Chưa triển khai chữ ký số hoặc nhật ký
chỉnh sửa phục vụ hệ thống bệnh án sử dụng thực tế.

API bệnh nhân: `GET /api/my-records/`, `GET /api/my-records/<id>/`.
API bác sĩ giữ đường dẫn `GET /api/doctor/records/` và chi tiết tương ứng.
Danh sách hỗ trợ `search`, `date` (YYYY-MM-DD), `year`, `limit` (1–100).
Chỉ API bác sĩ dùng `patient_user_id` để chọn bệnh nhân trong phạm vi được cấp quyền.

## Chạy kiểm thử

Backend nhanh, dùng SQLite tạm và không truy cập database MySQL đang làm việc:

```powershell
# Từ thư mục gốc, đã kích hoạt venv
python backend/manage.py test clinic_api --settings=backend.test_settings --noinput
```

Bài kiểm tra khóa đồng thời được bỏ qua trên SQLite vì cần MySQL thật. Nếu chạy
`python manage.py test clinic_api` với cấu hình MySQL thông thường, Django sẽ tạo
database test riêng; tài khoản MySQL phải có quyền tạo/xóa database test đó.

Kiểm thử trình duyệt (cần Google Chrome đã cài):

```powershell
cd frontend
npm ci
npm run test:e2e
```

Playwright tự khởi động frontend cổng 4174 và backend cổng 8011. Backend dùng
SQLite mới trong `.test-run/` cho mỗi lần chạy, không nạp seed vào MySQL của bạn.
Mặc định dùng Python trong `backend/venv`; nếu venv ở vị trí khác, đặt biến
`CLINIC_TEST_PYTHON` thành đường dẫn Python của venv trước khi chạy.
Kết quả và ảnh kiểm tra nằm trong `frontend/test-results/` và được Git bỏ qua.

Frontend có thể đổi địa chỉ API bằng `VITE_API_BASE_URL` trong
`frontend/.env.local`, ví dụ `VITE_API_BASE_URL=http://127.0.0.1:8000/api/`.
Backend phải cho phép origin frontend tương ứng khi đổi host/cổng.

## Tham chiếu thiết kế

[Mockup ĐATH_CNPM trên Figma](https://www.figma.com/design/OLGDcnT2iasJDWhMofmQ40)
là tham chiếu thiết kế. Đợt sửa này hoàn thiện chức năng từ source đang có; việc
đối chiếu đầy đủ kích thước, typography, asset và biểu đồ với mockup chưa hoàn tất
vì Figma MCP báo hết lượt đọc của gói Starter. Không coi bản hiện tại là bản khớp
hoàn toàn thiết kế hoặc đã sẵn sàng triển khai production.
# Thông báo trong ứng dụng

## Lịch hẹn không đến khám

Check-in sớm chỉ ghi nhận bệnh nhân đã đến. Bác sĩ chỉ được bắt đầu lập và lưu
bệnh án từ **giờ bắt đầu** của lịch hẹn, theo thời gian backend.
Ví dụ lịch 14:00–14:30 check-in lúc 13:45 vẫn phải chờ đến 14:00.
Dashboard, danh sách lịch khám và nút lưu bệnh án được khóa trước thời điểm này;
API cũng từ chối yêu cầu khám sớm. Bệnh nhân đã check-in vẫn có thể được khám
sau giờ kết thúc khung nếu đang chờ bác sĩ.

Mỗi khung khám kéo dài 30 phút. Ví dụ lịch 14:00–14:30 vẫn cho phép check-in lúc 14:30; sau 14:30, lịch còn `Confirmed` chuyển thành `No-show` (Không đến khám). Lịch đã check-in, hoàn tất hoặc hủy được giữ nguyên. Bệnh nhân, bác sĩ phụ trách và lễ tân nhận thông báo một lần khi chuyển trạng thái.

Backend kiểm tra lịch quá hạn khi có yêu cầu `/api/`. Để cập nhật liên tục ngay cả khi không có người truy cập, mở thêm terminal, kích hoạt môi trường ảo, vào thư mục `backend`, rồi chạy:

```powershell
python manage.py expire_appointments --watch
```

Lệnh kiểm tra mỗi giây; dừng bằng Ctrl+C. Khi triển khai, quản lý tiến trình này bằng dịch vụ chạy nền có tự khởi động lại, hoặc lên lịch chạy `python manage.py expire_appointments` định kỳ (độ trễ phụ thuộc lịch chạy). Cần chạy `python manage.py migrate` sau khi lấy code mới. Các lịch cũ chưa check-in đã hết khung giờ cũng được chuyển trạng thái khi bộ kiểm tra chạy.

Chuông thông báo có trên giao diện bệnh nhân, bác sĩ và lễ tân. Hệ thống lưu thông báo khi đặt lịch, đổi lịch, hủy lịch, check-in và hoàn tất khám. Khi đổi bác sĩ, bác sĩ cũ cũng nhận thông báo thay đổi. Nội dung thông báo không chứa chẩn đoán hay đơn thuốc.

Mỗi tài khoản chỉ xem và đánh dấu đã đọc thông báo của mình. Danh sách hiển thị 50 thông báo gần nhất, tự cập nhật mỗi 30 giây khi tab đang hiển thị, khi quay lại cửa sổ và khi mở chuông. Các cập nhật lịch hẹn là thông báo trong web, chưa gửi qua email hoặc push khi đóng trình duyệt. Email thiết lập mật khẩu là luồng riêng. Các lịch hẹn cũ không tạo thông báo hồi tố.

Sau khi cập nhật code, chạy `python manage.py migrate` trong thư mục `backend` với môi trường ảo đã kích hoạt để tạo bảng thông báo.
