# Lưu trữ profile và FSLogix
<!-- refs: storefs anf anfsvc anfquick anfsmb fsfiles s2d files filestiers filesad filesaadds filesperm filesrbac fileskerb redundancy fslogix fsprofile fscloudcache fsodfc fsexclude fsreg fsperm -->

## 1. Chọn nơi lưu profile container

FSLogix lưu profile thành file **VHD(X)** trên **SMB share**. Blob storage không dùng được, trừ khi dùng Cloud Cache với page blob.

| Lựa chọn | Hiệu năng | Công quản trị | Chi phí | Chọn khi đề nói |
|---|---|---|---|---|
| **Azure Files Standard** (GPv2, HDD) | Thấp, vừa | Thấp (PaaS) | Rẻ nhất | Pool nhỏ, "minimize cost" |
| **Azure Files Premium** (FileStorage, SSD) | Cao | Thấp | Vừa | "**SSD** + minimize admin effort + cost" (Q48) |
| **Azure NetApp Files** | **Cao nhất**, độ trễ dưới 1 ms | Vừa | Cao (capacity pool tối thiểu 1–4 TiB) | "**highest IOPS / lowest latency**", hàng nghìn người dùng (Q12, Q150) |
| **Storage Spaces Direct** (VM tự quản) | Cao | Cao | Cao | Khi bắt buộc tự quản lý |

**Loại tài khoản (hay bị lừa):**
- **StorageV2 Standard**: có Azure Files.
- **FileStorage (Premium file shares)**: có Azure Files premium.
- **StorageV2 Premium, StorageV1 Premium, BlockBlobStorage, BlobStorage**: **không có** file share để chứa FSLogix (Q228, Q296, Q322).
- Premium file share có dung lượng tối thiểu 100 GiB. Standard GPv2 có các tier **Transaction optimized / Hot / Cool** (Q21).

**Dự phòng (redundancy):**
- **Premium file share chỉ hỗ trợ LRS và ZRS**, không có GRS (Q63).
- Standard hỗ trợ LRS/ZRS/GRS/GZRS. Thứ tự từ cao đến thấp: GZRS > GRS > ZRS > LRS (đề Q228 xếp GRS > ZRS > LRS).
- Chịu lỗi một datacenter trong cùng region: **ZRS** + session host trải **availability zones** (Q211).

## 2. Xác thực SMB với Azure Files

| Session host join | Bật cho storage account | Người dùng |
|---|---|---|
| **AD DS** | **AD DS authentication**: join storage account vào domain bằng module **AzFilesHybrid** (`Join-AzStorageAccount`) (Q137, Q164, Q334) | Hybrid |
| **Entra Domain Services** | Identity source = **Microsoft Entra Domain Services** (Q114, Q187, Q288) | User trong Entra ID |
| **Microsoft Entra joined** | **Microsoft Entra Kerberos** (Q160, Q273) | Hybrid. Cloud-only mới có ở dạng preview (Q113). Host phải chạy Windows 10/11 hoặc Windows Server 2022, **không hỗ trợ Server 2019** (Q283). |

## 3. Hai lớp quyền (luôn cần cả hai)

![Thiếu một trong hai lớp là không mở được profile.](diagrams/share-perms.svg)

1. **Share-level (Azure RBAC)**:
   - **Storage File Data SMB Share Contributor**: quyền cho người dùng (đủ đọc/ghi).
   - *Elevated Contributor*: thêm quyền sửa ACL, dành cho admin.
   - *Reader*: chỉ đọc, không đủ cho profile.
2. **NTFS (directory/file)**, khuyến nghị cho FSLogix (Q315):

| Ai | Quyền | Áp dụng cho |
|---|---|---|
| Nhóm người dùng AVD | Modify | **This folder only** |
| **CREATOR OWNER** | Modify | **Subfolders and files only** |
| Admin | Full control | This folder, subfolders and files |

Muốn sửa NTFS lần đầu thì mount share bằng **storage account key**: `net use F: \\storage1.file.core.windows.net\share1 /user:localhost\storage1 <key>` (Q284).

Owner trên storage account **không** cấp quyền dữ liệu SMB (Q49).

## 4. Registry FSLogix (`HKLM\SOFTWARE\FSLogix\Profiles`)

| Giá trị | Tác dụng |
|---|---|
| `Enabled` = 1 | Bật Profile Container |
| `VHDLocations` | Đường dẫn UNC: `\\storage1.file.core.windows.net\profiles` (Q27, Q153). **Không** dùng `https://` hay `blob.core` |
| `CCDLocations` | Dùng cho **Cloud Cache**: `type=smb,connectionString=\\…;type=smb,connectionString=\\…`. **Không để cùng VHDLocations** (Q144, Q161) |
| `PreventLoginWithFailure` = 1 | Không gắn được profile thì chặn đăng nhập, không tạo profile cục bộ (Q178) |
| `RedirXMLSourceFolder` | Thư mục chứa **redirections.xml** (loại trừ thư mục khỏi profile) (Q156, Q176) |
| `ObjectSpecific\<SID>` | Cấu hình riêng cho từng user/group, khóa phải là **SID** (Q88, Q90) |

Office Container (ODFC) có nhánh riêng `HKLM\SOFTWARE\Policies\FSLogix\ODFC`. Template GPO: `fslogix.admx` vào `C:\Windows\PolicyDefinitions`, `.adml` vào `PolicyDefinitions\en-US` (Q188).

## 5. Nhóm Include/Exclude

Mỗi host có các nhóm local: *FSLogix Profile Include List* (mặc định Everyone), *Profile Exclude List*, *ODFC Include/Exclude List*.

- **Exclude thắng Include** (Q109, Q158).
- Muốn một admin chỉ dùng profile cục bộ: thêm vào **Profile Exclude List** (Q340).
- Mỗi host được đánh giá theo nhóm local **của chính host đó**.

## 6. Cloud Cache và dự phòng giữa region

![Profile Container dùng một vị trí. Cloud Cache ghi đồng thời lên nhiều vị trí và đọc từ cache cục bộ.](diagrams/fslogix-paths.svg)

- **Cloud Cache** ghi profile **đồng thời** lên nhiều vị trí (ví dụ storage ở 2 region) và đọc từ cache cục bộ. Đây là giải pháp cho yêu cầu "replicate **đồng bộ** giữa 2 region" hoặc "giữ profile khi mất một region" (Q227, Q341).
- GRS replicate **không đồng bộ** và cần failover thủ công.
- Loại trừ antivirus khi dùng Cloud Cache: thêm cả hai vị trí (Q83).

## 7. Azure NetApp Files: thứ tự triển khai

1. Đăng ký resource provider **Microsoft.NetApp**.
2. Tạo **NetApp account**.
3. Tạo **capacity pool** (service level Standard/Premium/Ultra).
4. Tạo **Active Directory connection** (bước 3 và 4 có thể đổi chỗ).
5. Tạo **SMB volume** (cần subnet delegate cho Microsoft.NetApp/volumes).

Sao lưu bằng **snapshot policy**: người dùng tự khôi phục file qua Previous Versions (Q195, Q212).

## 8. Storage Spaces Direct

- Cần feature **Failover Clustering**, witness là **Cloud Witness** (storage account) (Q15).
- Không có witness: tối thiểu **3 node** (Q56).
- Mirror 3 chiều chịu **2 lỗi đồng thời** (Q272).
