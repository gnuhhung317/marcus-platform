# Hướng dẫn Kỹ thuật: Hệ thống Tải tài liệu KYC Bảo mật bằng MinIO (Spring Boot)

Tài liệu này mô tả chi tiết giải pháp thiết kế, hạ tầng, luồng xử lý và cách xác thực cấu trúc tải lên tài liệu KYC (hình ảnh/video) trực tiếp lên MinIO thông qua cơ chế Pre-signed POST và hậu kiểm tra định dạng tập tin thực tế qua Magic Bytes ở Backend.

---

## 1. Kiến trúc luồng nghiệp vụ (Workflow Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor Client as Client / Frontend
    participant App as Spring Boot Backend
    participant DB as PostgreSQL
    participant MinIO as MinIO Storage

    Client->>App: POST /api/v1/kyc/presigned-upload-url (userId, documentType, contentType)
    App->>App: Kiểm tra hợp lệ dữ liệu đầu vào & giới hạn kích thước (Ảnh tối đa 10MB, Video tối đa 50MB)
    App->>MinIO: Tạo cấu trúc PostPolicy & Ký chữ ký số (Signature)
    MinIO-->>App: Dữ liệu Form đăng ký (URL, Policy, Signature, Creds)
    App->>DB: Lưu thông tin KYC Document (Status: PENDING, fileKey, type)
    App-->>Client: Trả về Form Data & documentId
    
    Client->>MinIO: POST [Bucket URL] (Multipart Form Data với tệp tin)
    Note over Client,MinIO: Kích thước và Content-Type được kiểm tra trực tiếp ở mức hạ tầng MinIO bằng PostPolicy
    MinIO-->>Client: Trả về HTTP 201 Created / 200 OK
    
    Client->>App: POST /api/v1/kyc/documents/{documentId}/confirm
    App->>MinIO: Gọi API Stat Object lấy Metadata thực tế của tệp tin đã tải lên
    App->>DB: Cập nhật thông tin KYC Document (Status: UPLOADED, actualSize)
    App-->>Client: Trả về 200 OK (Xác nhận thành công)
    
    Note over App: Tiến hành Async Magic Bytes Verification
    App->>MinIO: Tải về 8-12 byte đầu tiên của tệp tin
    App->>App: Kiểm tra cấu trúc Magic Bytes để xác định định dạng gốc thực tế
    alt Xác thực Magic Bytes Thành Công
        App->>DB: Cập nhật KYC Document (Status: VERIFIED)
    else Xác thực Magic Bytes Thất Bại
        App->>DB: Cập nhật KYC Document (Status: FAILED_VERIFICATION)
        App->>MinIO: Xóa tệp tin rác trên MinIO
    end
```

---

## 2. Các lỗ hổng bảo mật được giải quyết (Security Mitigations)

### Lỗ hổng 1: Tấn công từ chối dịch vụ làm tràn đĩa lưu trữ (Disk Exhaustion via Pre-signed PUT)
* **Vấn đề**: Sử dụng phương pháp Pre-signed PUT thông thường chỉ cung cấp một liên kết tải lên đơn giản, không giới hạn được kích thước tệp tin thực tế mà Client đẩy lên cho đến khi hết dung lượng ổ cứng.
* **Giải pháp**: Thay thế hoàn toàn bằng **Pre-signed POST (MinIO PostPolicy)**. Cơ chế này đính kèm các ràng buộc mã hóa trực tiếp vào Token ký:
  - Giới hạn khoảng kích thước (`content-length-range` từ `10 KB` tới `10 MB` cho ảnh và `50 MB` cho video).
  - Khớp định dạng `Content-Type` chính xác.
  MinIO sẽ từ chối ngay lập tức ở mức hạ tầng nếu Client gửi tệp tin vi phạm, bảo vệ hệ thống khỏi các tệp quá kích thước.

### Lỗ hổng 2: Giả mạo định dạng tập tin (Extension Spoofing & Trusting Client Content-Type)
* **Vấn đề**: Kẻ tấn công có thể đổi tên tệp thực thi độc hại `malware.exe` thành `selfie.jpg` và gửi lên để đánh lừa bộ lọc mở rộng tệp tin ở Client hoặc Header Content-Type giả lập.
* **Giải pháp**: Tích hợp quy trình kiểm duyệt **Magic Bytes (File Signatures)** bất đối xứng sau khi tải lên:
  - Khi Client xác nhận tải lên thành công (`/confirm`), hệ thống kích hoạt luồng xử lý bất tuần tự (`@Async`).
  - Backend tải một phần rất nhỏ đầu tệp tin (12 bytes) để so khớp chữ ký định dạng thực tế của tệp tin. Hệ thống chỉ nâng cấp trạng thái thành `VERIFIED` khi Magic Bytes trùng khớp.

---

## 3. Bảng chữ ký định dạng Magic Bytes tiêu chuẩn

Hệ thống hỗ trợ kiểm tra các định dạng KYC phổ biến sau:

| Loại Tài Liệu | Đuôi Tập Tin | Content-Type Dự Kiến | Magic Bytes (Hexadecimal) / Ký tự |
|---|---|---|---|
| `ID_FRONT` / `ID_BACK` / `SELFIE` | `.jpg`, `.jpeg` | `image/jpeg` | `FF D8 FF` |
| `ID_FRONT` / `ID_BACK` / `SELFIE` | `.png` | `image/png` | `89 50 4E 47 0D 0A 1A 0A` |
| `ID_FRONT` / `ID_BACK` | `.pdf` | `application/pdf` | `25 50 44 46` (Chuỗi `%PDF`) |
| `VIDEO_VERIFICATION` | `.mp4` | `video/mp4` | Chứa hộp `ftyp` (thường ở byte số 4-7: `66 74 79 70`) |

---

## 4. Cấu hình Hạ tầng & Ứng dụng

### Cấu hình Docker (`docker-compose.yml`)
Hạ tầng MinIO được bổ sung làm dịch vụ độc lập dùng chung mạng nội bộ của ứng dụng:
```yaml
  minio:
    image: minio/minio:RELEASE.2024-06-13T22-53-53Z
    container_name: marcus-minio
    ports:
      - "9000:9000"  # API Port
      - "9001:9001"  # Console Port
    environment:
      MINIO_ROOT_USER: marcus_admin
      MINIO_ROOT_PASSWORD: marcus_secure_pass_2026
    volumes:
      - minio_data:/data
    command: server /data --console-address ":9001"
```

### Cấu hình tham số Spring Boot (`application.yaml`)
```yaml
minio:
  endpoint: http://localhost:9000
  accessKey: marcus_admin
  secretKey: marcus_secure_pass_2026
  bucket: kyc-documents
```

---

## 5. Cấu trúc Các Thành Phần Đã Triển Khai

Hệ thống được tổ chức theo kiến trúc **Clean Architecture / Hexagonal Architecture**:

```
marcus-domain (Lớp Nghiệp vụ cốt lõi)
 ├── io/marcus/domain/model/KycDocument.java              # Entity chứa thông tin trạng thái KYC
 ├── io/marcus/domain/vo/KycDocumentType.java             # Enum: ID_FRONT, ID_BACK, SELFIE, VIDEO_VERIFICATION
 ├── io/marcus/domain/vo/KycStatus.java                   # Luồng trạng thái: PENDING -> UPLOADED -> VERIFIED / FAILED_VERIFICATION
 ├── io/marcus/domain/vo/PresignedPostData.java           # Dữ liệu URL & Form Fields để Client gửi lên MinIO
 ├── io/marcus/domain/port/StoragePort.java               # Port trừu tượng hóa các hành động với Storage
 └── io/marcus/domain/repository/KycDocumentRepository.java # Port quản lý thông tin ở DB

marcus-application (Lớp Điều phối Use Case)
 ├── io/marcus/application/usecase/GenerateKycUploadUrlUseCase.java # Tạo PostPolicy & Sinh Bản Ghi PENDING
 ├── io/marcus/application/usecase/ConfirmKycUploadUseCase.java     # Kiểm tra kích thước tệp tin thực tế & Đánh dấu UPLOADED
 ├── io/marcus/application/usecase/VerifyKycDocumentMagicBytesService.java # Xử lý bất tuần tự (@Async) kiểm tra Magic Bytes
 └── io/marcus/application/usecase/ListKycDocumentsUseCase.java     # Truy vấn lịch sử tài liệu theo UserId

marcus-infrastructure (Lớp Chuyển Đổi Công Nghệ)
 ├── io/marcus/infrastructure/adapter/storage/MinioConfig.java      # Cấu hình MinioClient & Tự động tạo bucket khi khởi chạy
 ├── io/marcus/infrastructure/adapter/storage/MinioStorageAdapter.java # Triển khai StoragePort gọi API của SDK MinIO
 └── io/marcus/infrastructure/persistence/JpaKycDocumentAdapter.java   # Triển khai lưu trữ xuống PostgreSQL qua Spring Data

marcus-api (Lớp Giao Tiếp Người Dùng)
 └── io/marcus/api/controller/KycController.java          # REST API Controllers cho các luồng nghiệp vụ
```

---

## 6. Hướng dẫn Tích hợp Phía Client (Frontend Integration)

1. **Bước 1**: Gọi API backend xin cấu trúc upload:
   ```http
   POST /api/v1/kyc/presigned-upload-url
   Content-Type: application/json
   
   {
     "userId": 1001,
     "documentType": "ID_FRONT",
     "contentType": "image/jpeg"
   }
   ```
   *Backend phản hồi:*
   ```json
   {
     "documentId": 123,
     "presignedPostData": {
       "uploadUrl": "http://localhost:9000/kyc-documents",
       "formData": {
         "key": "kyc/1001/ID_FRONT_4a781-...",
         "Content-Type": "image/jpeg",
         "policy": "eyJleHBpcmF0aW9uIjoyM...",
         "x-amz-signature": "45fba7c...",
         "x-amz-credential": "marcus_admin/20260615/us-east-1/s3/aws4_request"
       }
     }
   }
   ```

2. **Bước 2**: Thực hiện HTTP POST bằng Multipart Form Data trực tiếp lên MinIO (`uploadUrl`). 
   * **Chú ý quan trọng**: Phải thêm các cặp key-value từ `formData` vào Form của request **trước khi** append phần file tệp tin. Trường tệp tin phải được đặt tên là `file`.
   
   *Mã Javascript ví dụ:*
   ```javascript
   const res = await fetch('/api/v1/kyc/presigned-upload-url', { ... });
   const { documentId, presignedPostData } = await res.json();

   const form = new FormData();
   // 1. Thêm tất cả các trường dữ liệu bắt buộc của MinIO ký gửi
   Object.entries(presignedPostData.formData).forEach(([key, val]) => {
     form.append(key, val);
   });
   // 2. Append tệp tin thực tế vào cuối
   form.append('file', fileInput.files[0]);

   // 3. POST trực tiếp lên MinIO
   const uploadRes = await fetch(presignedPostData.uploadUrl, {
     method: 'POST',
     body: form
   });
   ```

3. **Bước 3**: Sau khi upload trực tiếp thành công, thông báo để Backend thực hiện hậu kiểm tra:
   ```http
   POST /api/v1/kyc/documents/123/confirm
   ```
   Ứng dụng sẽ kiểm tra tệp tin trên MinIO và lập tức khởi động tiến trình bất tuần tự kiểm duyệt cấu trúc tệp tin thực tế ở Backend.
