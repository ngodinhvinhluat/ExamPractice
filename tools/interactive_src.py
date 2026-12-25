"""Interactive answer specs for Hotspot / Drag & drop questions.

Hand-transcribed from the Answer area and answer images (img/qNNN-a*.webp, img/qNNN-k*.webp).
Helpers:
  S(id, [(label, [options], correct_index), ...])        dropdown boxes
  YN(id, [(statement, "Y" | "N"), ...])                   Yes/No statements (radio)
  D(id, pool, [(slot_label, answer), ...], reuse=False)   drag items into labelled slots
  O(id, pool, [answer in order])                          drag items into an ordered sequence
  P(id, [options], [correct options])                     click the correct areas of a screen (multi-pick)
Questions without a spec keep the image + self-grade flow.
"""
SPECS = {}


def S(i, boxes, note=None):
    SPECS[i] = {"kind": "select", "items": [{"label": l, "options": o, "answer": o[a]} for l, o, a in boxes]}
    if note: SPECS[i]["note"] = note


def P(i, options, answers):
    """Hotspot where you click areas/items: pick every correct entry."""
    for a in answers:
        assert a in options, (i, a)
    SPECS[i] = {"kind": "pick", "options": options, "answer": answers}


def YN(i, rows):
    SPECS[i] = {"kind": "yesno", "items": [{"label": l, "answer": "Yes" if a == "Y" else "No"} for l, a in rows]}


def D(i, pool, slots, reuse=False):
    for _, a in slots:
        assert a in pool, (i, a)
    SPECS[i] = {"kind": "drag", "pool": pool, "reuse": reuse, "items": [{"label": l, "answer": a} for l, a in slots]}


def O(i, pool, order, reuse=False):
    for a in order:
        assert a in pool, (i, a)
    assert reuse or len(set(order)) == len(order), i
    SPECS[i] = {"kind": "order", "pool": pool, "reuse": reuse, "answer": order}


DEV = ["Tablet only", "Tablet and phone only", "Tablet and laptop only", "Tablet, phone, and laptop"]
S(1, [("Record type:", ["A", "CNAME", "SRV", "TXT"], 3),
      ("Record value:", ["https://rdweb.wvd.microsoft.com/api/arm/feeddiscovery", "https://rdweb.wvd.microsoft.com/api/feeddiscovery",
                         "https://rdweb.wvd.microsoft.com/Feed/webfeed.aspx", "webfeeddiscovery.aspx"], 0)])
S(4, [("Remote Desktop client app:", DEV, 3), ("Remote Desktop web client:", DEV, 2)])
VM = ["Av2-series", "Dsv4-series", "NVv3-series"]
S(5, [("Pool1:", VM, 2), ("Pool2:", VM, 1)])
LIC = ["Microsoft 365 Enterprise E3 license", "Windows 10 Enterprise E3 license", "Windows Server client access license (CAL)",
       "Windows Server Remote Desktop Services client access license (RDS CAL)"]
S(11, [("Research:", LIC, 3), ("Finance:", LIC, 1)])
S(15, [("On each virtual machine, install:", ["The Failover Clustering feature", "The File Server Resource Manager role service", "The Remote Desktop Services role"], 0),
       ("Create:", ["An additional Azure virtual machine that runs Windows Server 2019", "An Azure NetApp Files share", "An Azure storage account", "Two shared disks"], 2)])
O(18, ["Create an image version.", "Create an Azure compute gallery.", "Generate a snapshot of VM1.", "Create an image definition.", "Back up VM1."],
  ["Create an Azure compute gallery.", "Create an image definition.", "Create an image version."])
CA = ["Access controls: Grant", "Access controls: Session", "Assignments: Conditions: Sign-in risk", "Assignments: Conditions: User risk"]
S(20, [("Policy1:", CA, 0), ("Policy2:", CA, 1)])
ST = ["Premium block blobs", "Premium file shares", "Premium page blobs", "Standard general-purpose v1", "Standard general-purpose v2"]
S(21, [("Share1:", ST, 1), ("Share2:", ST, 4)])
O(22, ["Create a capacity pool.", "Create a new NFS volume.", "Create a new SMB volume.", "Configure an Active Directory connection to the Azure AD tenant.",
       "Create a new Azure NetApp Files account.", "Configure an Active Directory connection to the on-premises domain."],
  ["Create a new Azure NetApp Files account.", "Create a capacity pool.", "Configure an Active Directory connection to the on-premises domain.", "Create a new SMB volume."])
D(23, ["A-Series", "B-Series", "E-Series", "F-Series", "N-Series"], [("HostPool1:", "F-Series"), ("HostPool2:", "E-Series"), ("HostPool3:", "N-Series")], reuse=True)
S(24, [("Set Cloud apps or actions to include:", ["Azure Windows VM Sign-in", "litware.com", "Windows Virtual Desktop"], 2),
       ("Set Session controls to include:", ["Persistent browser session", "Sign-in frequency", "Use app enforced restrictions"], 1)])
D(25, ["Automatic", "Breadth-first", "Depth-first", "Direct", "Personal", "Pooled"], [("Host pool mode:", "Pooled"), ("Load-balancing algorithm:", "Breadth-first")])
S(28, [("The host pool type is [answer choice].", ["pooled", "personal with direct assignment", "personal with automatic assignment"], 0),
       ("New sessions can occur on [answer choice] only.", ["WVD-0, WVD-1, and WVD-6", "WVD-0, WVD-1, WVD-3, and WVD-6", "WVD-0, WVD-1, WVD-2, WVD-5, and WVD-6"], 0)])
S(29, [("Cmdlet:", ["Disable-ScheduledTask", "Enable-ScheduledTask", "New-ScheduledTask", "Start-AppBackgroundTask"], 0),
       ('-TaskPath "\\Microsoft\\Windows\\AppxDeploymentClient\\" -TaskName', ['"License Validation"', '"Pre-staged app cleanup"', '"RemoteFXvGPUDisableTask"'], 1)])
O(30, ["Move the page file to drive C.", "Move the page file to Temporary Storage.", "Change the drive letter of Temporary Storage (D:).", "Mark Temporary Storage (D:) as Active.",
       "Add the new disk and assign drive D.", "Move the page file to System Reserved."],
  ["Move the page file to drive C.", "Change the drive letter of Temporary Storage (D:).", "Add the new disk and assign drive D.", "Move the page file to Temporary Storage."])
YN(33, [("You can use the operating system disk of VM1 as a source for a version of Image1.", "N"),
        ("You can use the operating system disk of VM2 as a source for a version of Image1.", "Y"),
        ("You can use the operating system disk of VM3 as a source for a version of Image1.", "N")])
O(34, ["Create a NetApp account.", "Create and assign a managed identity.", "Create a volume.", "Create a capacity pool.", "Create an Azure file share.", "Configure an Active Directory connection."],
  ["Create a NetApp account.", "Create a capacity pool.", "Configure an Active Directory connection.", "Create a volume."])
O(39, ["Register the NetApp Resource Provider.", "Create an Azure NetApp Files account.", "Create an Azure File Sync Storage Sync Service.", "Register for Azure NetApp Files.",
       "Create a capacity pool.", "Create a file share."],
  ["Register the NetApp Resource Provider.", "Create an Azure NetApp Files account.", "Create a capacity pool.", "Create a file share."])
S(42, [("Each session host in HostPool2 can accept", ["1 session", "15 sessions", "99,999 sessions"], 0),
       ("The first time a user connects, the user will connect to", ["a RemoteApp named Desktop", "a permanently assigned virtual machine", "a random virtual machine in the host pool"], 2)])
D(45, ["storage1", "storage2", "storage3", "storage4"], [("Custom image:", "storage1"), ("Profile containers:", "storage4")], reuse=True)
YN(49, [("User1 can access share1 by using Windows credentials.", "Y"), ("User2 can access share4 by using Windows credentials.", "N"),
        ("User2 can enable SMB Multichannel for storage2.", "Y")])
YN(51, [("User1 can connect to the P1-0.contoso.com session host.", "N"), ("User2 can connect to the P1-0.contoso.com session host.", "N"),
        ("User2 can connect to the P2-0.contoso.com session host.", "Y")])
S(54, [("Starting at 08:00, [answer choice] session hosts will start for ramp-up.", ["2", "4", "16", "20"], 1),
       ("New user sessions will be distributed [answer choice].", ["evenly across all available session hosts", "to the session host that has the lowest CPU usage",
                                                                  "to the session host with the most connections that has not reached the limit"], 0)])
S(55, [("Session hosts:", ["25", "75", "400", "1200"], 0), ("vCPUs per session host:", ["2", "4", "8", "16"], 1)])
P(57, ["Overview", "Activity log", "Access control (IAM)", "Tags", "Diagnose and solve problems", "Scaling plan", "RDP Properties", "Properties",
       "Scheduled agent updates", "Locks", "Application groups", "MSIX packages", "Session hosts"], ["Overview", "RDP Properties", "Properties"])
S(58, [("Role:", ["Desktop Virtualization Application Group Contributor", "Desktop Virtualization Contributor", "Desktop Virtualization Host Pool Contributor",
                  "Desktop Virtualization Workspace Contributor"], 0), ("Number of app groups:", ["1", "2", "3", "22"], 1)])
S(62, [("Custom configuration type:", ["Azure Resource Manager (ARM) template", "Bicep file", "MSI package", "Windows executable"], 0),
       ("Store in:", ["Azure Blob Storage", "Azure SQL Database", "Netlogon share on a domain controller", "Sysvol share on a domain controller"], 0)])
S(63, [("Redundancy:", ["Geo-redundant storage (GRS)", "Locally-redundant storage (LRS)", "Zone-redundant storage (ZRS)"], 2),
       ("Premium account type:", ["Block blobs", "File shares", "Page blobs"], 1)])
P(66, ["Assignments: Users and groups", "Assignments: Cloud apps or actions", "Assignments: Conditions", "Access controls: Grant", "Access controls: Session"],
  ["Assignments: Cloud apps or actions", "Access controls: Grant"])
YN(67, [("If User1 connects to Azure Virtual Desktop from the office in Boston, User1 is prompted for multi-factor authentication (MFA).", "Y"),
        ("If User1 connects to Azure Virtual Desktop from home, User1 is prompted for multi-factor authentication (MFA).", "Y"),
        ("If User1 connects to Microsoft Exchange Online from a Azure Virtual Desktop session, User1 is prompted for multi-factor authentication (MFA).", "N")])
YN(72, [("User1 is prompted for multi-factor authentication (MFA) at 09:10.", "Y"), ("User1 is prompted for multi-factor authentication (MFA) at 09:20.", "N"),
        ("User1 is prompted for multi-factor authentication (MFA) at 13:50.", "Y")])
S(77, [("Role to assign to User1:", ["Security Admin at the root management group level", "Security Admin at the subscription level", "Security administrator for contoso.com"], 2),
       ("Role required to assign the role to User1:", ["External Identity Provider administrator", "Global administrator", "Privileged role administrator"], 2)])
D(78, ["Assign Azure role-based access control (Azure RBAC) roles to AVDusers.", "Create a computer account for storage1.", "Generate a shared access signature (SAS).",
       "Assign NTFS permissions to AVDusers.", "Create a shared folder object for Profiles1."],
  [("Profiles1:", "Assign NTFS permissions to AVDusers."), ("Fabrikam.com:", "Assign Azure role-based access control (Azure RBAC) roles to AVDusers.")], reuse=True)
HOST = ["AG1", "Host1 and Host2", "Pool1", "WS1"]
S(81, [("Managed identity:", HOST, 1), ("Clipboard redirection:", HOST, 2)])
O(82, ["Change Bastion1 to the Standard SKU.", "On Bastion1, enable Kerberos authentication.", "On Bastion1, select Native Client Support.",
       "On Host1, enable just-in-time (JIT) VM access.", "On Device1, run the az network bastion rdp command."],
  ["Change Bastion1 to the Standard SKU.", "On Bastion1, select Native Client Support.", "On Device1, run the az network bastion rdp command."])
S(83, [("VHD and VHDX antivirus exclusions will be enabled for [answer choice].", ["the Cloud Cache folder only", "storageacct1 and storageacct2 only",
                                                                                  "the Cloud Cache folder, storageacct1, and storageacct2"], 2),
       ("Antivirus exclusions for the Microsoft Teams caching folder will be enabled for the [answer choice].",
        ["Cache folder only", "Media-stack folder and Cache folder", "Media-stack folder, Cache folder, and all text files"], 2)])
D(84, ["Azure Virtual Desktop", "Azure Windows VM Sign-in", "Microsoft Remote Desktop", "Office 365", "Windows Virtual Desktop Client"],
  [("Connecting to Azure Virtual Desktop by using a subscription feed:", "Azure Virtual Desktop"), ("Authenticating to a session host that has SSO enabled:", "Microsoft Remote Desktop")], reuse=True)
P(85, ["Networking", "Connect", "Disks", "Size", "Microsoft Defender for Cloud", "Advisor recommendations", "Extensions + applications", "Continuous delivery",
       "Availability + scaling", "Configuration", "Identity", "Properties", "Locks"], ["Connect", "Microsoft Defender for Cloud", "Configuration"])
S(87, [("To prepare the policy:", ["Compress Policy1.xml.", "Convert Policy1.xml to its binary form.", "Digitally sign Policy1.xml."], 1),
       ("Copy the policy to:", ["C:\\Windows\\System32\\AppLocker", "C:\\Windows\\System32\\Configuration", "C:\\Windows\\System32\\Codeintegrity\\CiPolicies\\Active",
                                "C:\\Windows\\SystemResources\\Windows\\UI.AccountsControl"], 2)])
YN(90, [("For Host1, you can configure user-specific FSLogix container settings for User1.", "Y"),
        ("For Host1, you can configure user-specific FSLogix container settings for User2.", "N"),
        ("For Host2, you can configure user-specific FSLogix container settings for User3.", "Y")])
S(95, [("Set Target resources to include:", ["Azure Windows VM Sign-in", "litware.com", "Azure Virtual Desktop"], 2),
       ("Set Session controls to include:", ["Persistent browser session", "Sign-in frequency", "Use app enforced restrictions"], 1)])
YN(97, [("User1 can sign in to the deployment by using number matching.", "Y"), ("User2 can sign in to the deployment by using number matching.", "N"),
        ("User3 can sign in to the deployment by using number matching.", "Y")])
US = ["User3 only", "User1 and User3 only", "User1, User2, and User3 only", "User1, User2, and User4 only", "User1, User2, User3 and User4"]
S(99, [("Host1:", US, 4), ("Host2:", US, 3)])
S(100, [("Use:", ["A FIDO2 security key", "Certificate-based authentication", "Microsoft Authenticator", "Temporary Access Pass", "Third-party software OATH tokens"], 2),
        ("Configure from:", ["Each session host", "Pool1", "The Microsoft Entra admin center"], 2)])
S(101, [("Target resources:", ["Authentication context", "Cloud apps", "User actions"], 1), ("Conditions:", ["Client apps", "Sign-in risk level", "User risk level"], 0),
        ("Grant:", ["Require approved client app", "Require authentication strength", "Require multifactor authentication"], 2)])
S(102, [("Prevent copy and paste by using the clipboard:", ["A compliance policy in Intune", "A configuration profile in Intune",
                                                           "A web content filtering policy in Defender for Endpoint", "RDP properties"], 1),
        ("Prevent access to websites:", ["A compliance policy in Intune", "A configuration profile in Intune", "A Defender for Endpoint policy", "RDP properties"], 2)])
YN(107, [("User1 can sign in to Host1 and access Microsoft XML Notepad.", "N"), ("User2 can sign in to Host1 and access Microsoft XML Notepad.", "Y"),
         ("User3 can sign in to Host1 and access Microsoft XML Notepad.", "Y")])
CP = ["Device platforms under Conditions", "Grant", "Session", "Target resources"]
S(110, [("Require MFA:", CP, 1), ("Require that the devices be marked as compliant:", CP, 1)])
U3 = ["User1 only", "User2 only", "User1 and User2 only", "User1 and User3 only", "User1, User2, and User3"]
S(111, [("Pool1:", U3, 1), ("Pool2:", U3, 4)])
YN(112, [("When User1 connects to Host1 by using Device1 and a default web browser, the desktop is watermark protected.", "Y"),
         ("When User connects to Host2 by using Device2 and a default web browser, the desktop is watermark protected.", "Y"),
         ("When User1 connects to Host1 by using Device1 and the Remote Desktop Connection client, the desktop is watermark protected.", "N")])
P(115, ["Overview", "Policies", "Insights and reporting", "Diagnose and solve problems", "Manage: Named locations", "Manage: Custom controls (Preview)",
        "Manage: Terms of use", "Manage: VPN connectivity", "Manage: Authentication contexts", "Manage: Authentication strengths", "Manage: Classic policies",
        "Monitoring: Sign-in logs", "Monitoring: Audit logs"], ["Policies", "Manage: Authentication strengths"])
S(117, [("Target resources:", ["Authentication context", "Resources (formerly cloud apps)", "User actions"], 1),
        ("Conditions:", ["Client apps", "Sign-in risk", "User risk"], 0),
        ("Access control:", ["Grant: Require approved client app", "Grant: Require authentication strength",
                             "Session: Require token protections for sign-in sessions (Preview)", "Session: Use Global Secure Access security profile"], 1)])
YN(118, [("User1 can authenticate to Azure Virtual Desktop session hosts without providing a password.", "Y"),
         ("When connecting to an Azure Virtual Desktop session host, User2 can authenticate by using a certificate or a smart card.", "N"),
         ("When connecting to an Azure Virtual Desktop session host, User3 must use a certificate to authenticate.", "Y")])
DEF = ["Account protection", "App & browser control", "Device security", "Firewall & network protection", "Virus & threat protection"]
S(119, [("Controlled folder access:", DEF, 4), ("Reputation-based protection:", DEF, 1)])
O(120, ["Delete the share1 snapshots.", "Unregister storage1.", "Disable soft delete for share1.", "Configure share1 to back up to Vault2.", "Stop the backup for share1."],
  ["Stop the backup for share1.", "Unregister storage1.", "Configure share1 to back up to Vault2."])
YN(123, [("User1 has PowerPoint listed in the Remote Desktop client.", "N"), ("User1 has Word listed in the Remote Desktop client.", "Y"),
         ("User2 has PowerPoint listed in the Remote Desktop client.", "N")])
S(133, [("For storage1:", ["Configure network routing.", "Configure a private endpoint.", "Configure the storage account type."], 1),
        ("For the session hosts:", ["Enable Write Accelerator.", "Increase the Virtual machine size.", "Add additional network adapters."], 1)])
O(136, ["Create an MSIX image.", "Generate a signing certificate.", "Upload the MSIX package to Share1.", "Generate an encryption certificate.",
        "Create an MSIX package.", "Upload the MSIX image to Share1."],
  ["Generate a signing certificate.", "Create an MSIX package.", "Create an MSIX image.", "Upload the MSIX image to Share1."])
S(137, [("For storage1:", ["Join to the contoso.com domain.", "Configure a shared access signature (SAS).", "Enable encryption by using customer-managed keys.",
                          "Configure Azure Active Directory Domain Services (AD DS) integration."], 0),
        ("To Group1, assign the role of:", ["Storage Blob Data Contributor", "Storage Blob Data Reader", "Storage File Data SMB Share Contributor",
                                            "Storage File Data SMB Share Reader"], 2)])
YN(146, [("User1 can see folder C:\\Folder1 on a session host.", "Y"), ("User2 can see folder C:\\Folder1 on a session host.", "Y"),
         ("User3 can see folder C:\\Folder1 on a session host.", "N")])
S(152, [("What is the maximum number of concurrent user sessions for the host pool?", ["5", "10", "15", "30", "50", "150"], 4),
        ("Where will the first five user sessions be created?", ["On five different session hosts", "On the same session host", "On three different session hosts"], 1)])
S(156, [("File name:", ["Exclude.xml", "Redirect.xml", "Redirections.xml"], 2), ("Registry setting:", ["KeepLocalDir", "NoProfileContainingFolder", "RedirXMLSourceFolder"], 2)])
O(157, ["Configure the EndOfLifeDate property for the image.", "Capture VM1 as a managed image.", "Perform the update on App1.",
        "Capture VM1 as an image version and store the version in the Azure Compute Gallery.", "From the Azure Compute Gallery, deploy VM1.", "Use Sysprep to generalize VM1."],
  ["From the Azure Compute Gallery, deploy VM1.", "Perform the update on App1.", "Use Sysprep to generalize VM1.",
   "Capture VM1 as an image version and store the version in the Azure Compute Gallery."])
YN(158, [("When connected to Host1, User1 will use an Office Container.", "N"),
         ("If User2 modifies the Microsoft Office settings for Host1, the modified settings will be applied to Host2.", "N"),
         ("If User3 adds a desktop shortcut to Host1, the shortcut will be available on Host2.", "Y")])
U4 = ["User2 only", "User1 and User2 only", "User2 and User3 only", "User1, User2, and User3 only", "User1, User2, User3, and User4"]
S(159, [("Full desktop:", U4, 4), ("App1:", U4, 4)])
D(160, ["Configure an Azure Storage connection string.", "Create a blob container.", "Create a file share.", "Create a Premium file shares storage account.",
        "Create a Premium page blobs storage account."],
  [("Step 1:", "Create a Premium file shares storage account."), ("Step 3 (after Step 2: Enable Azure AD Kerberos authentication):", "Create a file share.")])
S(161, [("Registry Value 1 (Type: DWORD, Value: 1):", ["Enabled", "PreventLoginWithFailure", "FlipFlopProfileDirectoryName", "DeleteLocalProfileWhenVHDShouldApply"], 0),
        ("Registry Value 2 (Type: MULTI_SZ, Value: type=smb,connectionString=<\\\\storage1...\\share1>;type=smb,connectionString=<\\\\storage2...\\share2>):",
         ["ODFC", "Profiles", "CCDLocations", "VHDLocations"], 2)])
O(162, ["Create a capacity pool.", "Configure a Microsoft-managed encryption key.", "Create a file share.", "Create a volume.", "Configure an Active Directory connection."],
  ["Create a capacity pool.", "Configure an Active Directory connection.", "Create a volume."])
D(164, ["Grant a NTFS permission.", "Assign a role-based access control (RBAC) role.", "Select Azure AD Kerberos.", "Generate a shared access signature (SAS) token.", "Join to Domain1."],
  [("storage1:", "Join to Domain1."), ("share1:", "Grant a NTFS permission.")], reuse=True)
FX = ["FSLogixAppsSetup.exe only", "FSLogixAppsRuleEditorSetup.exe only", "FSLogixAppsSetup.exe and FSLogixAppsRuleEditorSetup.exe only",
      "FSLogixAppsSetup.exe and FSLogixAppsJavaRuleEditorSetup.exe only", "FSLogixAppsSetup.exe, FSLogixAppsRuleEditorSetup.exe, and FSLogixAppsJavaRuleEditorSetup.exe"]
S(165, [("Administrative workstation:", FX, 4), ("Session host:", FX, 0)])
S(170, [("Storage type:", ["Azure block blobs", "Azure file shares", "Azure NetApp Files", "Azure page blobs"], 1),
        ("Registry key:", ["HKLM\\Software\\FSLogix\\Profiles\\CCDLocations", "HKLM\\Software\\FSLogix\\Profiles\\VHDLocations", "HKLM\\Software\\Policies\\FSLogix\\ODFC\\VHDLocations"], 1)])
O(175, ["Run msixmgr.exe to convert the MSIX package into a VHDX file.", "Add the MSIX package to a host pool.", "Store the MSIX package in Azure Files.",
        "Store the VHDX file in Azure Files.", "Use the Convert-VHD PowerShell cmdlet to convert App1 into a VHDX file.", "Use the MSIX Packaging Tool to convert App1 into an MSIX package."],
  ["Use the MSIX Packaging Tool to convert App1 into an MSIX package.", "Run msixmgr.exe to convert the MSIX package into a VHDX file.",
   "Store the VHDX file in Azure Files.", "Add the MSIX package to a host pool."])
D(181, ["AppGroup1", "Host1", "Pool1", "Workspace1"], [("Connection:", "Pool1"), ("Feed:", "Workspace1"), ("Global:", "Workspace1")], reuse=True)
YN(182, [("The apps have access to GPU resources.", "Y"), ("The deployment minimizes licensing costs.", "Y"),
         ("User modifications are persistent between the session hosts.", "Y")])
D(183, ["Create an inbound rule for destination port 3389.", "Install the Remote Desktop WebRTC Redirector Service.",
        "Set the IsWVDEnvironment registry key to a DWORD value of 1.", "Set the UseHardwareEncoding registry key to a DWORD value of 1."],
  [("Session hosts:", "Install the Remote Desktop WebRTC Redirector Service."), ("Client devices:", "Set the UseHardwareEncoding registry key to a DWORD value of 1.")], reuse=True)
OD = ["Client devices only", "Session hosts only", "Client devices and session hosts"]
S(186, [("Install the OneDrive sync app on the:", OD, 1), ("To support OneDrive in a remote session, configure the OneDrive registry values on the:", OD, 1)])
WP = ["C:\\Windows", "C:\\Windows\\en-US", "C:\\Windows\\System32", "C:\\Windows\\System32\\en-US", "C:\\Windows\\PolicyDefinitions", "C:\\Windows\\PolicyDefinitions\\en-US"]
S(188, [("fslogix.admx:", WP, 4), ("fslogix.adml:", WP, 5)])
S(191, [("Service updates will be applied to Pool1 [answer choice].", ["as soon as the updates are released", "once every 30 days", "once the updates are generally available"], 1),
        ("New user connections will be [answer choice].", ["connected to the session host that has the highest number of existing connections and has not reached the maximum session limit",
                                                           "evenly distributed across all available hosts", "rejected once five sessions are established"], 0)])
O(195, ["Create an Azure NetApp account.", "Register the NetApp Resource Provider.", "Register the Azure NetApp snapshot policy feature.", "Create a snapshot policy.",
        "Apply a snapshot policy to a volume."],
  ["Register the Azure NetApp snapshot policy feature.", "Create a snapshot policy.", "Apply a snapshot policy to a volume."])
S(207, [("Outbound URL:", ["*.wvd.microsoft.us", "*eh.servicebus.windows.net", "gcs.prod.monitoring.core.windows.net", "kms.core.windows.net"], 3),
        ("Outbound port:", ["80", "389", "443", "1688"], 3)])
S(211, [("HostPool1:", ["Availability zones", "Azure Backup", "Azure Site Recovery", "Azure Traffic Manager"], 0),
        ("storage1:", ["Geo-redundant storage (GRS)", "Geo-zone-redundant storage (GZRS)", "Locally-redundant storage (LRS)", "Zone-redundant storage (ZRS)"], 3)])
YN(213, [("RDP Shortpath is used when User2 is in Location1 and connects to Host1.", "N"), ("RDP Shortpath is used when User1 is in Location1 and connects to Host2.", "N"),
         ("RDP Shortpath is used when User1 is in Location2 and connects to Host1.", "Y")])
O(218, ["Create a backup policy and configure a backup.", "Grant permissions for the vault.", "Create a backup vault.", "Configure a managed identity.", "Create a Recovery Services vault."],
  ["Create a backup vault.", "Create a backup policy and configure a backup.", "Grant permissions for the vault."])
S(221, [("HostPool1 is a [answer choice].", ["personal host pool that uses automatic assignment.", "personal host pool that uses direct assignment.",
                                             "pooled host pool that uses breadth-first load balancing.", "pooled host pool that uses depth-first load balancing."], 3),
        ("The Max session limit setting of HostPool1 must be set to [answer choice] to maximize performance and provide user access if a single session host fails.",
         ["15", "20", "30", "60"], 1)])
BK = ["Backup1 only", "Recovery1 only", "Backup1 and Backup2 only", "Backup1 and Recovery1 only", "Recovery1 and Recovery2 only", "Backup1, Backup2, Recovery1 and Recovery2"]
S(222, [("FSLogix profile containers:", BK, 1), ("Data disks:", BK, 0)])
O(228, ["storage1", "storage2", "storage3", "storage4", "storage5"], ["storage1", "storage5", "storage2"])
YN(229, [("The FSLogix user profiles in Pool1 can be backed up to Vault1.", "N"), ("The FSLogix user profiles in Pool2 can be backed up to Vault2.", "Y"),
         ("P3-0 can be backed up to Vault4.", "N")])
S(230, [("Configure:", ["A scaling plan", "Drain mode", "RDP Properties", "Start VM on Connect"], 0),
        ("Assign:", ["Desktop Virtualization Contributor for RG1", "Desktop Virtualization Contributor for Sub1", "Desktop Virtualization Power on Contributor for RG1",
                     "Desktop Virtualization Power on Contributor for Sub1"], 3)])
S(231, [("Role:", ["Desktop Virtualization Power On Contributor", "Virtual Machine Administrator Login", "Virtual Machine User Login"], 0), ("Scope:", ["Pool1", "RG1", "Sub1"], 2)])
N5 = ["1", "2", "3", "4", "7"]
S(234, [("Maximum number of maintenance windows:", N5, 1), ("Maximum number of retries:", N5, 3)])
BP = ["From Backup1, create a backup policy only.", "From Recovery1, create a standard backup policy only.", "From Recovery1, create an Enhanced backup policy only.",
      "From Recovery1, create a standard backup policy or an Enhanced backup policy"]
S(235, [("Pool1:", BP, 2), ("Pool2:", BP, 3)])
S(239, [("DSCP value:", ["0", "1", "32", "46", "63"], 3), ("Executable:", ["DataExchangeHost.exe", "lsass.exe", "RdpSa.exe", "RdpSaProxy.exe", "Svchost.exe"], 4)])
DK = ["Disk1 only", "Pool1 only", "Disk1 and share1 only", "P1-0 and Disk1 only", "P1-0 and share1 only", "Pool1, P1-0, and Disk1 only"]
S(240, [("Backup1:", DK, 0), ("Recovery1:", DK, 4)])
S(242, [("In the subscription:", ["Enable Application Insights", "Deploy a Log Analytics workspace", "Deploy a SCOM Managed Instance"], 1),
        ("On the session hosts, deploy:", ["The Azure Connected Machine agent", "The Azure Monitor Agent", "The Windows Azure VM Agent"], 1)])
EV = ["Every hour", "Every four hours", "Every eight hours", "Every 12 hours", "Every 24 hours"]
S(243, [("profiles1:", EV, 1), ("Session hosts:", EV, 4)])
S(244, [("Table (line 1 of the query):", ["WVDCheckpoints", "WVDConnections", "WVDManagement"], 1),
        ('| where UserName == "user1@contoso.com" | sort by TimeGenerated asc, CorrelationId | summarize [answer choice] (CorrelationId) by bin (TimeGenerated, Id)',
         ["count", "countif", "dcount"], 2)])
O(245, ["Create a project in Azure Migrate.", "Register the Lakeside tool with Azure Migrate.", "Add the Azure Advisor recommendation digest.",
        "Install agents on the virtual machines that have the Pool3 prefix.", "Install agents on the virtual machines that have the Pool2 prefix.", "Create a Recovery Service vault."],
  ["Create a project in Azure Migrate.", "Register the Lakeside tool with Azure Migrate.", "Install agents on the virtual machines that have the Pool2 prefix."])
S(246, [("Host1:", ["Windows Server 2019 Datacenter – x64 Gen 1", "Windows Server 2019 Datacenter – x64 Gen 2", "Windows Server 2019 Datacenter Server Core – x64 Gen 2",
                    "Windows Server 2019 Datacenter with Containers – x64 Gen 1"], 1),
        ("Host2:", ["Windows 10 Pro N – x64 Gen 2", "Windows 10 Enterprise – x64 Gen 2", "Windows 10 Enterprise 2019 LTSC – x64 Gen 1",
                    "Windows 10 Enterprise multi-session – x64 Gen 1"], 3)])
NET = ["A private endpoint", "A service endpoint", "A VPN gateway", "Virtual Network peering"]
S(247, [("VNet1:", NET, 3), ("VNet2:", NET, 0)])
YN(248, [("You can use VM1 as a source for the version of the image definition.", "N"), ("You can use VM2 as a source for the version of the image definition.", "Y"),
         ("You can use VM3 as a source for the version of the image definition.", "N")])
GP = ["Computer Configuration in Group Policy", "The computer properties in Active Directory", "The HostPool1 properties", "The user properties in Active Directory",
      "User Configuration in Group Policy", "User settings in Azure AD"]
S(249, [("Roaming user profiles:", GP, 0), ("Folder Redirection:", GP, 4)])
S(253, [("First action:", ["Build a new virtual machine named SH2 by using image version 0.0.1.", "For image version 0.0.1, set Exclude from latest to Yes.",
                           "For image version 0.0.2, set Exclude from latest to Yes."], 0),
        ("Second action:", ["From Pool1, deploy a new session host.", "On SH2, install the Azure Virtual Desktop agent.", "On SH2, install the Azure Connected Machine agent."], 0)])
LC = ["A Microsoft 365 E1 license", "A Microsoft 365 E5 license", "A Windows 365 Enterprise license", "Per-user access pricing"]
S(255, [("Number of subscriptions:", ["0", "1", "2"], 1), ("Internal users:", LC, 1), ("External users:", LC, 3)])
S(257, [("Service:", ["Azure compute gallery", "Image templates", "Images", "Templates"], 1), ("Identity:", ["Group1", "Managed1", "Principal1", "User1"], 1)])
YN(262, [("Host1 can successfully ping Host2.", "N"), ("Host1 can successfully ping Host3.", "N"), ("Host2 can successfully ping Host3.", "Y")])
S(280, [("To prepare VM1, run:", ["sysprep /audit /reboot", "sysprep /generalize /restart /oobe", "sysprep /generalize /shutdown /oobe /mode:vm"], 2),
        ("To capture and share VM1:", ["Create a new image definition and capture and share VM1 as image version 0.0.1", "Create a new image version 0.0.2 on IMG1.",
                                       "Create a new image version 0.0.3 on IMG2."], 0)])
S(281, [("Select:", ["Capture", "Hibernate", "Stop"], 0), ("Operating system state:", ["Generalized", "Reset", "Specialized"], 0)])
D(284, ["key1", "SAS1", "share1", "storage1", "SubID1"],
  [("net use F: \\\\storage1.file.core.windows.net\\share1 /user:Azure\\[value 1]", "storage1"), ("[value 2] (password)", "key1")], reuse=True)
S(285, [("[Answer choice] can be changed before deployment.", ["Load balancing algorithm", "Max session limit", "Virtual machine location"], 0),
        ("To enable external access from the internet, you must configure [answer choice].", ["public inbound ports", "the virtual machine location", "the virtual network"], 0)])
D(287, ["RDS Client Access License", "Microsoft 365 E5", "Per-user access pricing", "Windows 365 Enterprise"],
  [("User1:", "Microsoft 365 E5"), ("User2:", "RDS Client Access License")], reuse=True)
D(288, ["Assign the Storage File Data SMB Share Contributor role to users and grant permissions.", "Assign the Storage File Data SMB Share Reader role to users and grant permissions.",
        "Enable Microsoft Entra Kerberos authentication for share1.", "Enable the Microsoft Entra Domain Services identity source for share1.",
        "Enable the Microsoft Entra Kerberos identity source for share1."],
  [("Step 1:", "Enable the Microsoft Entra Domain Services identity source for share1."),
   ("Step 2 (Step 3: Set registry keys on the session hosts to use Profile Containers.):", "Assign the Storage File Data SMB Share Contributor role to users and grant permissions.")])
S(291, [("Role service:", ["Remote Desktop Connection Broker", "Remote Desktop Gateway", "Remote Desktop Session Host", "Remote Desktop Web Access"], 2),
        ("Value:", ["The host pool name", "The registration key", "The X509.3 certificate", "User credentials"], 1)])
OD2 = ["Client device only", "Session hosts only", "Client device and session hosts"]
S(292, [("Install OneDrive on the:", OD2, 1), ("Configure a registry value on the:", OD2, 1)])
D(298, ["az bicep install", "az bicep build", "az bicep publish", "az deployment group create", "az desktopvirtualization hostpool create"],
  [("Step 1:", "az bicep build"), ("Step 3 (after Step 2: az group create):", "az deployment group create")])
O(302, ["Create a custom script to build an image template.", "Build a custom image.", "Create an Azure compute gallery.", "Create a VM image definition.",
        "Create a custom image template."],
  ["Create an Azure compute gallery.", "Create a VM image definition.", "Create a custom image template.", "Build a custom image."])
RD = ["Remote Desktop Connection", "The Remote Desktop app", "Windows App"]
S(303, [("Multiple monitors:", RD, 1), ("Camera redirection:", RD, 0)])
D(312, ["Azure File Sync", "Azure Front Door", "FSLogix Cloud Cache", "One host pool that contains session hosts in both the East US Azure region and the West US Azure region",
        "Two host pools that each contains session hosts in the East US Azure region",
        "One host pool that contains session hosts in the East US Azure region and one host pool that contains session hosts in the West US Azure region"],
  [("Design:", "One host pool that contains session hosts in the East US Azure region and one host pool that contains session hosts in the West US Azure region"),
   ("Service:", "FSLogix Cloud Cache")])
S(314, [("Host pool type:", ["Automatic", "Direct", "Personal", "Pooled"], 3), ("Load balancing algorithm type:", ["Automatic", "Breadth-first", "Depth-first"], 2)])
S(317, [("Convert the virtual disk to:", ["Dynamically expanding VHD", "Fixed-size VHD", "Fixed-size VHDX"], 1),
        ("Store the virtual disk by using:", ["Azure Blob Storage", "Azure Container Registry", "Azure Files"], 0)])
S(323, [("For internet name resolution, modify the:", ["Caching configuration of DNS resolvers in the Boston office", "DNS resolvers in the Boston office to use the ISP's DNS servers as forwarders",
                                                       "DNS resolvers in the Chennai office to use the ISP's DNS servers as forwarders"], 2),
        ("To validate the round-trip time to Azure Virtual Desktop, use:", ["Virtual Desktop Optimization Tool", "Azure Virtual Desktop Experience Estimator",
                                                                            "Connection troubleshooting in Azure Network Watcher"], 1)])
AD = ["Admin2 only", "Admin2 and Admin4 only", "Admin1, Admin2, and Admin4 only", "Admin2, Admin3, and Admin4 only", "Admin1, Admin2, Admin3, and Admin4"]
OP = ["Operator1 only", "Admin1 and Admin3 only", "Operator1 and Admin1 only", "Operator1 and Operator3 only", "Operator1, Operator2, and Operator3"]
S(324, [("Can create Pool4:", AD, 1), ("Can join session hosts to the domain:", OP, 0)])
S(325, [("Number of users that can connect to Pool4:", ["5", "7", "15", "35", "70"], 3),
        ("Number of session hosts to support five concurrent user sessions:", ["1", "2", "3", "4", "5"], 0)])
S(332, [("Can create Pool4:", AD, 1), ("Can join session hosts to the domain:", OP, 0)])
O(334, ["Create a file share and configure share permissions.", "Sign in to VM1 as Admin1.", "Run the Join-AzStorageAccountForAuth cmdlet.", "Sign in to VM1 as CloudAdmin1.",
        "Install the AzFilesHybrid PowerShell module."],
  ["Create a file share and configure share permissions.", "Sign in to VM1 as Admin1.", "Install the AzFilesHybrid PowerShell module.", "Run the Join-AzStorageAccountForAuth cmdlet."])
S(336, [("Set Cloud apps or actions to include:", ["Azure Virtual Desktop", "Azure Virtual Desktop Azure Resource Manager Provider", "Azure Virtual Desktop Client"], 0),
        ("Set Session controls to include:", ["Persistent browser session", "Sign-in frequency", "Use app enforced restrictions"], 1)])

# Q343-Q364: only in the 365-question edition (tools/extra)
S(345, [("Target resources:", ["Authentication context", "All resources (formerly 'All cloud apps')", "User actions"], 1),
        ("Conditions:", ["Client apps", "Sign-in risk level", "User risk level"], 0),
        ("Grant:", ["Require approved client app", "Require token protection for sign-in sessions", "Require multifactor authentication"], 2)])
S(347, [("Command:", ["dism.exe", "expand.exe", "msixmgr.exe", "msiexec.exe"], 2), ("Format:", ["CIM", "VHD", "VHDX", "WIM"], 0)])
S(348, [("Windows app:", DEV, 3), ("Remote Desktop web client:", DEV, 2)])
S(354, [("User1:", ["Desktop Virtualization Session Host Operator", "Desktop Virtualization User Session Operator", "Privileged Role Administrator", "User Access Administrator"], 3),
        ("User2:", ["Desktop Virtualization Application Group Contributor", "Desktop Virtualization Host Pool Contributor",
                    "Desktop Virtualization Session Host Operator", "Desktop Virtualization User Session Operator"], 3)])
S(355, [("Recreate share1:", ["As an Azure Blob Storage container", "In an Azure Files Premium share", "On a Storage Spaces Direct storage volume"], 1),
        ("Configure:", ["Azure Files identity-based authentication", "Azure File Sync cloud tiering on the session hosts", "SMB Multichannel"], 2)])
S(363, [("Convert ImageC.vhdx to:", ["Dynamically expanding VHD", "Fixed-size VHD", "Fixed-size VHDX"], 1),
        ("Upload the virtual disk to:", ["Azure Blob Storage", "Azure Container Registry", "Azure Files"], 0)])
