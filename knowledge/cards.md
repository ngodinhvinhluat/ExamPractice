# Thẻ nhớ

Mỗi dòng "- mặt trước :: mặt sau", nhóm theo chủ đề (## id chủ đề). Mã thẻ sinh từ mặt trước, nên sửa mặt trước thì thẻ được tính là thẻ mới.

## vm-sizing
- Chữ **s** trong tên size (D4**s**_v5) nghĩa là gì? :: Hỗ trợ **Premium SSD**
- Chữ **a** và **d** trong tên size (D4**ads**_v5)? :: **a** = CPU AMD, **d** = có đĩa tạm cục bộ
- Dòng VM cho VDI cần GPU đồ họa (CAD, dựng video)? :: **NV-series** (NVv3, NVadsA10 v5). NC/ND là GPU cho tính toán/AI
- Dòng VM tích CPU credit khi rảnh? :: **B-series** (burstable)
- Dòng VM nhiều RAM trên mỗi vCPU? :: **E-series**
- Dòng VM nhiều CPU trên mỗi RAM? :: **F-series**
- Dòng VM đa dụng cho Office/Teams, pooled multi-session? :: **D-series** có chữ s (Dsv4, Dsv5)
- Người dùng/vCPU: Light, Medium, Heavy, Power? :: **6, 4, 2, 1**
- Số vCPU tối thiểu khuyến nghị cho host multi-session? :: **4 vCPU** (không dùng 2 vCPU cho môi trường thật)
- Công thức số host? :: ⌈người dùng **đồng thời** ÷ người mỗi host⌉
- Max session limit để chịu được 1 host hỏng? :: Tổng phiên ÷ (số host − 1)
- Ephemeral OS disk hợp với loại pool nào? :: **Pooled** + FSLogix (mất dữ liệu khi reimage/deallocate)
- Trusted launch cần VM thế hệ nào? :: **Gen2**
- Băng thông mạng VM giới hạn theo gì? :: Theo **size VM**. Thêm NIC không tăng băng thông
- Quota vCPU tính theo gì? :: Theo **region** và theo **family**. Hết quota thì gửi yêu cầu tăng quota
- Tiết kiệm cho host chạy cả ngày ổn định nhiều năm? :: **Reserved Instances** 1 hoặc 3 năm (tới khoảng 70%)
- Vì sao không dùng Spot VM cho người dùng thật? :: Spot VM **có thể bị thu hồi** bất kỳ lúc nào

## licensing
- License nào có quyền dùng Windows client cho AVD? :: **M365 E3/E5/A3/A5/F3/Business Premium**, **Windows Enterprise E3/E5**, Windows Education A3/A5, Windows VDA E3/E5
- Office 365 E1/E3 có quyền Windows cho AVD không? :: **Không**. Mua thêm **Windows Enterprise E3** (Q17)
- Session host Windows Server cần license gì? :: **RDS CAL** kèm Software Assurance (hoặc RDS User Subscription)
- Người dùng bên ngoài (khách hàng, đối tác) dùng AVD trả tiền thế nào? :: **Per-user access pricing**
- Per-user access pricing bật ở đâu? :: Ở cấp **subscription**
- Per-user access pricing có bao gồm compute không? :: **Không**. Vẫn trả compute, storage, networking
- Per-user access pricing có dùng cho Windows Server không? :: **Không**, Windows Server vẫn cần RDS CAL (Q166)
- Thuộc tính VM cho quyền multi-tenant hosting Windows client? :: `LicenseType = Windows_Client`
- Lệnh sửa LicenseType cho VM đã có? :: `$vm.LicenseType = "Windows_Client"; Update-AzVM`
- Dịch vụ AVD (broker, gateway, web client) có tính phí không? :: **Không**, chỉ trả license và hạ tầng

## host-pools
- Một host pool có tối đa mấy Desktop app group? :: **1** (RemoteApp app group thì nhiều)
- App group đăng ký vào workspace ở location nào? :: **Cùng location** với host pool
- Người dùng không thấy app dù đã được gán. Lỗi hay gặp? :: App group **chưa đăng ký vào workspace**
- Registration token hạn tối đa? :: **27 ngày**
- Breadth-first đưa phiên mới vào host nào? :: Host có **ít phiên nhất**
- Depth-first đưa phiên mới vào host nào? :: Host **nhiều phiên nhất chưa đạt max session limit**
- Load balancing mặc định? :: **Breadth-first**
- Host nhận phiên mới khi nào? :: Available + **drain mode Off** + chưa đạt max session limit
- Drain mode làm gì? :: **Không nhận phiên mới**, phiên cũ vẫn chạy
- Personal pool: Automatic và Direct assignment? :: Automatic: gán VM trống khi người dùng kết nối lần đầu. Direct: admin gán sẵn
- Đăng xuất phiên người dùng bằng PowerShell? :: `Remove-AzWvdUserSession` (Az.DesktopVirtualization)
- Đổi tên hiển thị của RemoteApp? :: `Update-AzWvdApplication -FriendlyName`
- Windows Server làm session host cần cài role gì trước agent? :: **RD Session Host**
- Validation environment nên là pool nào? :: Pool **nhỏ**, nhận bản cập nhật dịch vụ AVD trước
- Scheduled agent updates: số maintenance window tối đa? :: **2** window

## scaling
- 4 giai đoạn của một schedule trong scaling plan? :: **Ramp-up → Peak → Ramp-down → Off-peak**
- Công thức số host autoscale cần? :: Phiên ÷ (max session limit × **capacity threshold**)
- Minimum percentage of hosts 20% với pool 20 host? :: **4 host** bật sẵn
- Điều kiện gán scaling plan cho host pool? :: **Cùng region** và **cùng loại pool** (pooled/personal)
- Role cho scaling plan? :: **Desktop Virtualization Power On Off Contributor** cho service principal **Azure Virtual Desktop**
- Role cho Start VM on Connect? :: **Desktop Virtualization Power On Contributor** cho service principal **Azure Virtual Desktop**
- Start VM on Connect bật ở đâu? :: **Properties của host pool**
- Start VM on Connect bật VM khi nào? :: Khi **mọi host đang chạy đã hết chỗ**
- Ramp-up có tắt host không? :: **Không**, ramp-up không tắt host để tránh ảnh hưởng người dùng
- Ramp-down không bật force logoff thì host còn phiên thế nào? :: **Chờ** người dùng tự đăng xuất rồi mới tắt
- Runbook Azure Automation xác thực bằng gì? :: **Managed identity** (Run As account đã ngừng)
- Biến loại trừ VM trong Start/Stop VMs during off-hours v1? :: `External_ExcludeVMNames`

## network
- Session host cần cổng inbound nào? :: **Không cần**. Reverse connect, agent gọi ra ngoài
- Giới hạn người dùng theo vị trí truy cập AVD? :: **Conditional Access + named locations**
- Service tag cho NSG outbound của AVD? :: **WindowsVirtualDesktop** (kèm AzureCloud, AzureMonitor…)
- FQDN tag trên Azure Firewall? :: **WindowsVirtualDesktop**, **Office365**
- Azure Firewall network rule dùng FQDN cần bật? :: **DNS Proxy**
- Endpoint kích hoạt Windows? :: `azkms.core.windows.net:1688`
- DNS cho session host join domain đặt ở đâu? :: **DNS servers của VNet** trỏ về DC
- Gateway VPN nằm trong subnet tên gì? :: **GatewaySubnet**
- Thêm dải mạng on-prem mới cho VPN S2S? :: Sửa **address space của local network gateway**
- VNet peering có bắc cầu không? :: **Không**. Cần NVA/gateway + UDR
- Private DNS zone cho private endpoint Azure Files? :: `privatelink.file.core.windows.net`
- Private Link AVD: connection, feed, global gắn vào đâu? :: connection → **host pool**, feed → **workspace**, global → **workspace placeholder**
- Bước đầu khi dùng Private Link cho AVD? :: Re-register provider **Microsoft.DesktopVirtualization**
- RDP Shortpath managed networks: cổng UDP trên host? :: **UDP 3390**
- Web client có hỗ trợ RDP Shortpath? :: **Không**
- QoS cho RDP cần gì trước và DSCP bao nhiêu? :: **RDP Shortpath**, DSCP **46 (EF)** cho svchost.exe
- Băng thông mỗi phiên Light, Medium, Heavy, Power (tham khảo đề)? :: **1,5 / 3 / 5 / 15 Mbps**
- Dùng mstsc qua Azure Bastion cần gì? :: **Standard SKU** + **Native client support**
- JIT VM access thuộc gói nào và cần gì? :: **Defender for Servers Plan 2**, cần **NSG**

## identity
- Host join AD DS: user nào đăng nhập được? :: Chỉ user **hybrid** (sync từ AD)
- Host join Entra DS: user cloud-only có từ trước cần làm gì? :: **Đổi mật khẩu** để sinh password hash
- Nhóm được phép join máy vào Entra DS? :: **AAD DC Administrators**
- GPO có sẵn trong Entra DS? :: **AADDC Users** và **AADDC Computers**
- Host Entra-joined: role để đăng nhập Windows? :: **Virtual Machine User Login** (hoặc Administrator Login)
- RDP property cho thiết bị không join Entra vào host Entra-joined? :: `targetisaadjoined:i:1`
- RDP property bật Entra authentication/SSO? :: `enablerdsaadauth:i:1`
- CA: bắt xác thực lại sau N giờ? :: **Session → Sign-in frequency**
- CA: chỉ áp dụng khi dùng trình duyệt? :: **Conditions → Client apps → Browser**
- CA: bắt passwordless/phishing-resistant? :: **Grant → Require authentication strength**
- App trong Target resources để bắt MFA khi vào AVD? :: **Azure Virtual Desktop** (9cdead84-…)
- App cho SSO vào session host? :: **Windows Cloud Login** / Microsoft Remote Desktop
- Number matching cấu hình ở đâu? :: Entra admin center → **Authentication methods** → Microsoft Authenticator
- Tắt gì trước khi dùng Conditional Access? :: **Security defaults**
- Host AD ở nhiều region: tăng tốc xác thực? :: **DC ghi được** ở mỗi region + **AD site** (không dùng RODC)

## rbac
- Quyền người dùng cuối để mở desktop/app? :: **Desktop Virtualization User** trên **app group**
- Role gửi tin nhắn, đăng xuất phiên người dùng? :: **User Session Operator**
- Role bật drain mode, xóa session host? :: **Session Host Operator**
- Role sửa RDP Properties của host pool? :: **Host Pool Contributor**
- Host Pool Contributor tạo VM được không? :: **Không**, cần thêm **Virtual Machine Contributor**
- Application Group Contributor gán người dùng được không? :: **Không**, cần thêm **User Access Administrator**
- Role quản lý workspace? :: **Workspace Contributor**
- Role xem mọi tài nguyên AVD? :: **Desktop Virtualization Reader**
- Desktop Virtualization Contributor không làm được gì? :: **Gán role** cho người khác, **tạo VM**
- Owner trên storage account có quyền dữ liệu SMB? :: **Không**, cần role **Storage File Data SMB Share…**
- Ai gán được Entra role Security Administrator? :: **Privileged Role Administrator**

## storage-fslogix
- FSLogix lưu profile dưới dạng gì, ở đâu? :: File **VHD(X)** trên **SMB share**
- Storage cho profile: lowest latency, highest IOPS? :: **Azure NetApp Files**
- Storage cho profile: SSD + ít công quản trị + chi phí vừa? :: **Azure Files Premium** (FileStorage)
- Loại storage account có Azure Files premium? :: **FileStorage**
- Loại account không có file share cho FSLogix? :: **BlockBlobStorage, BlobStorage, StorageV2/V1 Premium**
- Premium file share hỗ trợ redundancy nào? :: **LRS và ZRS** (không có GRS)
- Dung lượng tối thiểu của Premium file share? :: **100 GiB**
- Chịu lỗi một datacenter trong region? :: **ZRS** + session host trải **availability zones**
- Host AD DS: bật gì cho storage account? :: **AD DS authentication** bằng **AzFilesHybrid** (`Join-AzStorageAccount`)
- Host Entra DS: identity source cho storage? :: **Microsoft Entra Domain Services**
- Host Entra-joined: identity source cho storage? :: **Microsoft Entra Kerberos**
- Entra Kerberos có hỗ trợ Windows Server 2019 không? :: **Không** (cần Win 10/11 hoặc Server 2022)
- Role share-level cho người dùng FSLogix? :: **Storage File Data SMB Share Contributor**
- NTFS cho nhóm người dùng AVD? :: **Modify**, **This folder only**
- NTFS cho CREATOR OWNER? :: **Modify**, **Subfolders and files only**
- Mount share lần đầu để sửa NTFS bằng gì? :: **Storage account key** (`net use … /user:localhost\storage1 <key>`)
- Nhánh registry FSLogix Profile Container? :: `HKLM\SOFTWARE\FSLogix\Profiles`
- `VHDLocations` dạng nào? :: UNC: `\\storage1.file.core.windows.net\profiles` (không https, không blob)
- Cloud Cache dùng giá trị nào? :: `CCDLocations` (type=smb,connectionString=…), **không** để cùng VHDLocations
- Chặn đăng nhập khi không gắn được profile? :: `PreventLoginWithFailure = 1`
- Loại trừ thư mục khỏi profile? :: **redirections.xml**, chỉ chỗ bằng `RedirXMLSourceFolder`
- Cấu hình riêng theo user/group trong FSLogix? :: `ObjectSpecific\<SID>` (khóa là **SID**)
- Nhánh registry Office Container? :: `HKLM\SOFTWARE\Policies\FSLogix\ODFC`
- Include và Exclude cùng lúc thì sao? :: **Exclude thắng**
- Profile replicate đồng bộ giữa 2 region? :: **FSLogix Cloud Cache**
- Thứ tự Azure NetApp Files? :: Provider **Microsoft.NetApp** → NetApp account → capacity pool → AD connection → SMB volume
- Storage Spaces Direct không witness cần mấy node? :: **3 node**
- Witness cho Storage Spaces Direct trên Azure? :: **Cloud Witness** (storage account)

## images
- Thứ tự tạo trong Compute Gallery? :: **Gallery → Image definition → Image version**
- Image cho session host AVD phải là? :: **Generalized** (Sysprep)
- Lệnh Sysprep chuẩn cho VM Azure? :: `sysprep /generalize /oobe /shutdown /mode:vm`
- Image phải có replica ở đâu? :: Ở **region của host pool**
- "Latest" chọn version nào? :: Version cao nhất **không bật Exclude from latest**
- VM Trusted launch cần image definition thế nào? :: Security type **Trusted launch**
- Định dạng đĩa Azure nhận khi upload từ Hyper-V? :: **VHD fixed size** (không phải VHDX)
- Lệnh chuyển VHDX sang VHD fixed? :: `Convert-VHD -VHDType Fixed`
- Resource provider cho Azure VM Image Builder? :: **Microsoft.VirtualMachineImages**
- Danh tính cho Image Builder? :: **User-assigned managed identity**
- Trước khi cài language pack cần tắt gì? :: Scheduled task **Pre-staged app cleanup**
- Ngăn Windows gỡ language pack không dùng? :: GPO **Turn off cleanup of unused language packs**
- Không nên cài gì trong image? :: **AVD Agent** (cần token) và script onboarding Defender chạy trước Sysprep
- Image trong gallery có backup bằng Azure Backup được không? :: **Không**

## apps
- App attach: ứng dụng chạy thế nào? :: Đóng gói và **mount động** vào phiên, không cài vào OS
- Công cụ tạo gói MSIX? :: **MSIX Packaging Tool**
- Công cụ giải nén MSIX vào VHDX/CIM? :: `msixmgr.exe`
- Image app attach lưu ở đâu? :: **SMB share** (không dùng Blob)
- App attach hỗ trợ Windows Pro không? :: **Không**, chỉ Enterprise và multi-session
- Điều kiện người dùng thấy app attach? :: Được gán **cả app group lẫn package**
- Registry cho Teams biết đang chạy trên AVD? :: `HKLM\SOFTWARE\Microsoft\Teams\IsWVDEnvironment = 1`
- Thiếu gì thì Teams chỉ chat được? :: **Remote Desktop WebRTC Redirector Service**
- Điều kiện tiên quyết cho Teams mới trên host? :: **Microsoft Visual C++ Redistributable**
- Cài OneDrive cho mọi người dùng trên host? :: `OneDriveSetup.exe /allusers`
- OneDrive tự chạy cùng RemoteApp? :: Khóa **Run** trong HKLM **trên session host**
- App Masking: thư mục đặt file .fxr/.fxa? :: `C:\Program Files\FSLogix\Apps\Rules` trên **mọi host**
- App Masking: user hay group ưu tiên? :: **User** ưu tiên hơn group
- Web client không có trên đâu? :: **Internet Explorer** và **điện thoại**
- Email discovery dùng bản ghi DNS? :: **TXT** `_msradc`
- Reset Remote Desktop client? :: `msrdcw.exe /reset`
- mstsc có kết nối AVD qua broker không? :: **Không**, và không hỗ trợ watermark

## security-ux
- RDP property tắt clipboard? :: `redirectclipboard:i:0`
- RDP property tắt âm thanh? :: `audiomode:i:2`
- RDP property chỉnh scale hiển thị? :: `desktopscalefactor:i:125`
- RDP Properties không làm được gì? :: Idle timeout, giới hạn thời lượng phiên, lọc Internet, chặn chạy app
- Đường dẫn GPO giới hạn thời gian phiên? :: RDS → Remote Desktop Session Host → **Session Time Limits**
- Đăng xuất ngay khi ngắt kết nối? :: *Set time limit for disconnected sessions* = **Immediately**
- Computer và User Configuration trùng nhau thì bên nào thắng? :: **Computer** thắng
- User settings trong GPO link vào OU chứa máy cần gì? :: **Loopback processing**
- Chặn chụp màn hình trên client? :: **Screen capture protection**
- Watermark AVD dùng gì? :: Mã **QR** (client không hỗ trợ như mstsc thì không có watermark)
- Chặn chạy .exe ngoài danh sách cho phép? :: **AppLocker** hoặc **WDAC**
- WDAC: chuyển XML sang binary bằng lệnh gì? :: `ConvertFrom-CIPolicy`
- Chỉ cho phép VM extension đã duyệt? :: **Azure Policy**
- Antimalware cho VM Azure? :: **Microsoft Antimalware extension**
- Windows Server cần gì để có Defender for Endpoint? :: **Defender for Servers**
- Kiểm tra trạng thái Defender AV? :: `Get-MpComputerStatus`
- Counter đo phiên giật do thiếu tài nguyên? :: `RemoteFX Graphics(*)\Frames Skipped/Second`
- Lấy session ID trên host? :: `qwinsta`

## monitor-bcdr
- AVD Insights đọc dữ liệu từ đâu? :: **Log Analytics workspace** (qua Azure Monitor Agent và diagnostic settings)
- Bảng có ClientOS, ClientVersion, CorrelationId? :: `WVDConnections`
- Đếm số lần kết nối trong KQL dùng gì? :: `dcount(CorrelationId)` theo `bin(TimeGenerated, 1d)`
- Khuyến nghị "No validation environment enabled" hiện ở đâu? :: **Azure Advisor**
- Thay thế Update Management cũ? :: **Azure Update Manager**
- Vault sao lưu Azure VM và Azure Files? :: **Recovery Services vault**
- Vault sao lưu managed disk và blob? :: **Backup vault**
- VM Trusted launch cần backup policy nào? :: **Enhanced policy**
- Vault có ở region khác tài nguyên được không? :: **Không**, phải cùng region
- Một storage account đăng ký với mấy Recovery Services vault? :: **Một**. Đổi vault: Stop backup → Unregister → cấu hình vault mới
- Host pool có chứa host ở nhiều region được không? :: **Được**, nhưng thường nên **mỗi region một host pool**. Dùng chung một pool khi đề yêu cầu active-active với **một workspace**
- DR rẻ, failover thủ công? :: **Active-passive**
- DR cho personal host pool? :: **Azure Site Recovery** (cần Recovery Services vault)
- Đánh giá RDS trước khi chuyển sang AVD? :: **Azure Migrate + Lakeside SysTrack**
- Module cần cho script chuyển UPD sang FSLogix? :: **Hyper-V, ActiveDirectory, Pester**
