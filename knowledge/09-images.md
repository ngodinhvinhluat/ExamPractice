# Image tùy chỉnh và Azure Compute Gallery
<!-- refs: gallery imgver sysprep imagebuilder customimage lang optimize tempdrive -->

## 1. Cấu trúc Azure Compute Gallery

![Image phải được generalize trước khi capture, và phải có replica ở region của host pool.](diagrams/image-pipeline.svg)

Thứ tự tạo: **Gallery → Image definition → Image version** (Q18).

| Quy tắc | Câu ví dụ |
|---|---|
| Nguồn của image version phải **cùng region** với image definition/version đang tạo | Q33, Q248 |
| Session host AVD phải tạo từ image **Generalized** (Sysprep) | Q32, Q47 |
| Image phải có replica ở **region của host pool** | Q32, Q59 |
| Thêm region: sửa **replication** của image version (thêm target region). Version mới cũng replicate theo. | Q10, Q224 |
| "Latest" = version cao nhất **không** bật *Exclude from latest* | Q19 |
| VM **Trusted launch** phải dùng definition có security type **Trusted launch** | Q280 |
| Gallery chỉ lưu image. Image không được backup bằng Azure Backup | Q194 |

<!-- quiz -->
? Thứ tự tạo trong Azure Compute Gallery?
+ Gallery → Image definition → Image version
- Image version → Image definition → Gallery
- Image definition → Gallery → Image version
= Gallery chứa definition, definition chứa các version (Q18).
? Host pool ở West Europe, image version chỉ có replica ở East US. Cần làm gì?
+ Thêm West Europe vào replication của image version
- Đổi region của host pool
- Đổi image sang Specialized
= Image phải có replica ở region của host pool (Q10, Q59).
? "Latest" chọn image version nào?
+ Version cao nhất không bật Exclude from latest
- Version tạo gần nhất
- Version có nhiều replica nhất
= "Latest" là version số cao nhất trong các version không bật *Exclude from latest*, không phụ thuộc ngày tạo (Q19).
<!-- /quiz -->

## 2. Generalize bằng Sysprep

- `sysprep /generalize /oobe /shutdown /mode:vm` xóa SID và tên máy, nên mỗi VM tạo ra là duy nhất (Q31, Q280).
- Specialized giữ nguyên danh tính máy, chỉ hợp để nhân bản một máy cụ thể.
- *Audit mode* là trạng thái **chưa** generalize.
- Trên portal: VM → **Capture** → chọn Generalized → lưu vào gallery (Q251, Q281).
- Cập nhật app trong image: tạo VM từ version cũ → cập nhật → Sysprep → capture thành **version mới** (Q157).

<!-- quiz -->
? Image cho session host AVD phải ở trạng thái nào?
+ Generalized (đã Sysprep)
- Specialized
- Audit mode
= Generalize xóa SID và tên máy, nên mỗi VM tạo ra là duy nhất (Q32, Q47).
<!-- /quiz -->

## 3. Upload đĩa từ Hyper-V

Azure chỉ nhận **VHD** (không phải VHDX), loại **fixed size**:

```powershell
Convert-VHD -Path ImageC.vhdx -DestinationPath ImageC.vhd -VHDType Fixed
```

Gen2 vẫn dùng được. Upload lên **Blob storage** (page blob) hoặc thẳng vào managed disk (Q46, Q286, Q311, Q317, Q318).

<!-- quiz -->
? Đĩa Hyper-V `ImageC.vhdx` loại dynamic. Trước khi upload lên Azure cần làm gì?
+ Chuyển sang VHD loại fixed size
- Chuyển sang VHDX loại fixed
- Nén thành file ZIP
= Azure chỉ nhận VHD fixed size (Q46, Q286).
<!-- /quiz -->

## 4. Azure VM Image Builder và custom image template

- Đăng ký resource provider **Microsoft.VirtualMachineImages** (Q266).
- Cần **user-assigned managed identity** có quyền trên resource group/gallery (Q257, Q301).
- Custom image template của AVD có sẵn các bước tích hợp như Time zone redirection, Disable Storage Sense, cài language pack, FSLogix… Thứ tự: Gallery → Definition → **Custom image template** → **Build** (Q302).

<!-- quiz -->
? Azure VM Image Builder cần danh tính nào?
+ User-assigned managed identity có quyền trên resource group/gallery
- System-assigned managed identity của gallery
- Service principal Azure Virtual Desktop
= Image Builder chạy dưới user-assigned managed identity, nên identity này cần quyền ghi vào resource group và gallery (Q257, Q301).
<!-- /quiz -->

## 5. Language pack cho image multi-session

1. **Tắt scheduled task "Pre-staged app cleanup"** trước khi cài, nếu không modern app sẽ mất gói ngôn ngữ (Q29).
2. Cài language pack, Local Experience Pack, cập nhật inbox apps.
3. Ngăn Windows tự gỡ gói không dùng: GPO **Turn off cleanup of unused language packs** (task LPRemove) (Q206).

<!-- quiz -->
? Trước khi cài language pack vào image multi-session nên làm gì?
+ Tắt scheduled task "Pre-staged app cleanup"
- Chạy Sysprep
- Cài AVD Agent
= Nếu không tắt, modern app có thể mất gói ngôn ngữ (Q29).
<!-- /quiz -->

## 6. Nên cài sẵn trong image

- **Nên:** FSLogix, OneDrive (per-machine), Teams (bản VDI), Microsoft 365 Apps, language pack, bản cập nhật Windows, các tối ưu VDI.
- **Không nên:** AVD Agent (cần token), script onboarding Defender for Endpoint chạy **trước** Sysprep (Q98, Q116).

<!-- quiz -->
? Script onboarding Defender for Endpoint cho VDI chạy khi nào?
- Trước khi Sysprep image
+ Ở lần khởi động đầu của session host (startup script/GPO)
- Không cần chạy
= Chạy trước Sysprep sẽ làm mọi VM trùng định danh trong Defender (Q98, Q116).
<!-- /quiz -->
