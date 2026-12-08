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

<!-- quiz -->
? Hàng nghìn người dùng, đề yêu cầu "lowest latency, highest IOPS" cho profile. Chọn gì?
- Azure Files Standard
- Azure Files Premium
+ Azure NetApp Files
= ANF có hiệu năng cao nhất, độ trễ dưới 1 ms (Q12, Q150).
? Loại storage account nào **không** chứa được FSLogix profile?
- StorageV2 Standard
- FileStorage
+ BlockBlobStorage
= BlockBlobStorage chỉ có blob, không có file share (Q228, Q296).
? Premium file share hỗ trợ redundancy nào?
+ LRS và ZRS
- LRS, ZRS và GRS
- Chỉ GRS
= Premium file share không có GRS (Q63).
<!-- /quiz -->

## 2. Xác thực SMB với Azure Files

| Session host join | Bật cho storage account | Người dùng |
|---|---|---|
| **AD DS** | **AD DS authentication**: join storage account vào domain bằng module **AzFilesHybrid** (`Join-AzStorageAccount`) (Q137, Q164, Q334) | Hybrid |
| **Entra Domain Services** | Identity source = **Microsoft Entra Domain Services** (Q114, Q187, Q288) | User trong Entra ID |
| **Microsoft Entra joined** | **Microsoft Entra Kerberos** (Q160, Q273) | Hybrid. Cloud-only mới có ở dạng preview (Q113). Host phải chạy Windows 10/11 hoặc Windows Server 2022, **không hỗ trợ Server 2019** (Q283). |

<!-- quiz -->
? Host Microsoft Entra joined, profile trên Azure Files. Bật gì cho storage account?
- AD DS authentication (AzFilesHybrid)
+ Microsoft Entra Kerberos
- Microsoft Entra Domain Services
= Host Entra-joined dùng Entra Kerberos (Q160, Q273).
? Host join AD DS on-prem. Join storage account vào domain bằng gì?
+ Module AzFilesHybrid, lệnh `Join-AzStorageAccount`
- Lệnh `Add-Computer`
- Azure Policy
= AzFilesHybrid tạo tài khoản máy cho storage account trong AD (Q137, Q164).
<!-- /quiz -->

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

<!-- quiz -->
? Quyền NTFS cho nhóm người dùng AVD trên share FSLogix nên là gì?
+ Modify, áp dụng This folder only
- Full control, áp dụng This folder, subfolders and files
- Read, áp dụng Subfolders and files only
= Nhóm người dùng chỉ cần tạo thư mục của mình ở gốc share (Q315).
? CREATOR OWNER nên có quyền gì?
+ Modify, áp dụng Subfolders and files only
- Full control, áp dụng This folder only
- Không cần quyền
= Người tạo thư mục profile có quyền trên chính thư mục đó, nhưng không thấy thư mục của người khác (Q315).
<!-- /quiz -->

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

**Thử tay:** chọn kiểu join và nơi lưu, xem các bước cần làm, rồi sửa registry để lab báo lỗi. Các nút "Tìm lỗi" nạp sẵn cấu hình sai hay gặp trong đề.

<!-- widget: fslogix -->

<!-- quiz -->
? Giá trị `VHDLocations` nào đúng?
+ `\\storage1.file.core.windows.net\profiles`
- `https://storage1.file.core.windows.net/profiles`
- `\\storage1.blob.core.windows.net\profiles`
= FSLogix cần đường dẫn UNC tới SMB share (Q27, Q153).
? Dùng Cloud Cache thì đặt đường dẫn ở đâu?
+ Chỉ trong `CCDLocations`
- Cả `VHDLocations` và `CCDLocations`
- Chỉ trong `VHDLocations`
= Không để CCDLocations cùng VHDLocations (Q144, Q161).
? Không gắn được profile thì phải chặn đăng nhập. Đặt giá trị nào?
+ `PreventLoginWithFailure = 1`
- `DeleteLocalProfileWhenVHDShouldApply = 1`
- `Enabled = 0`
= PreventLoginWithFailure chặn đăng nhập thay vì tạo profile cục bộ (Q178).
<!-- /quiz -->

## 5. Nhóm Include/Exclude

Mỗi host có các nhóm local: *FSLogix Profile Include List* (mặc định Everyone), *Profile Exclude List*, *ODFC Include/Exclude List*.

- **Exclude thắng Include** (Q109, Q158).
- Muốn một admin chỉ dùng profile cục bộ: thêm vào **Profile Exclude List** (Q340).
- Mỗi host được đánh giá theo nhóm local **của chính host đó**.

<!-- quiz -->
? User1 thuộc cả Profile Include List và Profile Exclude List. Kết quả là gì?
- Dùng FSLogix profile
+ Không dùng FSLogix, dùng profile cục bộ
- Không đăng nhập được
= Exclude thắng Include (Q109, Q158).
<!-- /quiz -->

## 6. Cloud Cache và dự phòng giữa region

![Profile Container dùng một vị trí. Cloud Cache ghi đồng thời lên nhiều vị trí và đọc từ cache cục bộ.](diagrams/fslogix-paths.svg)

- **Cloud Cache** ghi profile **đồng thời** lên nhiều vị trí (ví dụ storage ở 2 region) và đọc từ cache cục bộ. Đây là giải pháp cho yêu cầu "replicate **đồng bộ** giữa 2 region" hoặc "giữ profile khi mất một region" (Q227, Q341).
- GRS replicate **không đồng bộ** và cần failover thủ công.
- Loại trừ antivirus khi dùng Cloud Cache: thêm cả hai vị trí (Q83).

<!-- quiz -->
? Cần profile replicate đồng bộ giữa hai region. Chọn gì?
+ FSLogix Cloud Cache với storage ở hai region
- Storage account GRS
- Azure Backup
= GRS replicate không đồng bộ. Cloud Cache ghi đồng thời lên nhiều vị trí (Q227, Q341).
<!-- /quiz -->

## 7. Azure NetApp Files: thứ tự triển khai

1. Đăng ký resource provider **Microsoft.NetApp**.
2. Tạo **NetApp account**.
3. Tạo **capacity pool** (service level Standard/Premium/Ultra).
4. Tạo **Active Directory connection** (bước 3 và 4 có thể đổi chỗ).
5. Tạo **SMB volume** (cần subnet delegate cho Microsoft.NetApp/volumes).

Sao lưu bằng **snapshot policy**: người dùng tự khôi phục file qua Previous Versions (Q195, Q212).

<!-- quiz -->
? Bước đầu tiên khi triển khai Azure NetApp Files?
+ Đăng ký resource provider Microsoft.NetApp
- Tạo SMB volume
- Tạo capacity pool
= Thứ tự: provider → NetApp account → capacity pool → AD connection → SMB volume.
<!-- /quiz -->

## 8. Storage Spaces Direct

- Cần feature **Failover Clustering**, witness là **Cloud Witness** (storage account) (Q15).
- Không có witness: tối thiểu **3 node** (Q56).
- Mirror 3 chiều chịu **2 lỗi đồng thời** (Q272).

<!-- quiz -->
? Storage Spaces Direct không có witness cần tối thiểu bao nhiêu node?
- 2
+ 3
- 4
= Không có witness thì cần ít nhất 3 node (Q56).
<!-- /quiz -->
