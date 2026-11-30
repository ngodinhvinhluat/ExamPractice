# Image tùy chỉnh và Azure Compute Gallery
<!-- refs: gallery imgver sysprep imagebuilder customimage lang optimize tempdrive -->

## 1. Cấu trúc Azure Compute Gallery

```
Gallery ─> Image definition (OS, Gen1/Gen2, Generalized/Specialized, Security type) ─> Image version (1.0.0, 1.1.0…) ─> Replica ở các region
```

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

## 2. Generalize bằng Sysprep

- `sysprep /generalize /oobe /shutdown /mode:vm` xóa SID và tên máy, nên mỗi VM tạo ra là duy nhất (Q31, Q280).
- Specialized giữ nguyên danh tính máy, chỉ hợp để nhân bản một máy cụ thể.
- *Audit mode* là trạng thái **chưa** generalize.
- Trên portal: VM → **Capture** → chọn Generalized → lưu vào gallery (Q251, Q281).
- Cập nhật app trong image: tạo VM từ version cũ → cập nhật → Sysprep → capture thành **version mới** (Q157).

## 3. Upload đĩa từ Hyper-V

Azure chỉ nhận **VHD** (không phải VHDX), loại **fixed size**:

```powershell
Convert-VHD -Path ImageC.vhdx -DestinationPath ImageC.vhd -VHDType Fixed
```

Gen2 vẫn dùng được. Upload lên **Blob storage** (page blob) hoặc thẳng vào managed disk (Q46, Q286, Q311, Q317, Q318).

## 4. Azure VM Image Builder và custom image template

- Đăng ký resource provider **Microsoft.VirtualMachineImages** (Q266).
- Cần **user-assigned managed identity** có quyền trên resource group/gallery (Q257, Q301).
- Custom image template của AVD có sẵn các bước tích hợp như Time zone redirection, Disable Storage Sense, cài language pack, FSLogix… Thứ tự: Gallery → Definition → **Custom image template** → **Build** (Q302).

## 5. Language pack cho image multi-session

1. **Tắt scheduled task "Pre-staged app cleanup"** trước khi cài, nếu không modern app sẽ mất gói ngôn ngữ (Q29).
2. Cài language pack, Local Experience Pack, cập nhật inbox apps.
3. Ngăn Windows tự gỡ gói không dùng: GPO **Turn off cleanup of unused language packs** (task LPRemove) (Q206).

## 6. Nên cài sẵn trong image

- **Nên:** FSLogix, OneDrive (per-machine), Teams (bản VDI), Microsoft 365 Apps, language pack, bản cập nhật Windows, các tối ưu VDI.
- **Không nên:** AVD Agent (cần token), script onboarding Defender for Endpoint chạy **trước** Sysprep (Q98, Q116).
