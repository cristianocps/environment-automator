"""
Database seeder for populating curated software catalog and collections.
"""
from sqlalchemy.orm import Session
from app.models.software import Software, InstallationMethod
from app.models.collection import SoftwareCollection, CollectionSoftware
from app.models.user import User
import uuid


def seed_software(db: Session):
    """
    Seed the database with curated software.
    """
    software_list = [
        # Development Tools
        {
            "identifier": "microsoft.vscode",
            "name": "Visual Studio Code",
            "description": "Free source-code editor with support for debugging, syntax highlighting, and extensions",
            "category": "development",
            "official_website": "https://code.visualstudio.com/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Microsoft.VisualStudioCode", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "vscode", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "code", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "visual-studio-code", "priority": 10},
            ]
        },
        {
            "identifier": "git.git",
            "name": "Git",
            "description": "Distributed version control system for tracking changes in source code",
            "category": "development",
            "official_website": "https://git-scm.com/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Git.Git", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "git", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "git", "priority": 10},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "yum", "package_name": "git", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "git", "priority": 10},
            ]
        },
        {
            "identifier": "nodejs.nodejs",
            "name": "Node.js",
            "description": "JavaScript runtime built on Chrome's V8 engine",
            "category": "development",
            "official_website": "https://nodejs.org/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "OpenJS.NodeJS", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "nodejs", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "nodejs", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "node", "priority": 10},
            ]
        },
        {
            "identifier": "python.python",
            "name": "Python",
            "description": "High-level programming language for general-purpose programming",
            "category": "development",
            "official_website": "https://www.python.org/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Python.Python.3.11", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "python", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "python3", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "python@3.11", "priority": 10},
            ]
        },
        {
            "identifier": "docker.desktop",
            "name": "Docker Desktop",
            "description": "Platform for developing, shipping, and running applications in containers",
            "category": "development",
            "official_website": "https://www.docker.com/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Docker.DockerDesktop", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "docker-desktop", "priority": 5},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "docker", "priority": 10},
            ]
        },
        {
            "identifier": "postman.postman",
            "name": "Postman",
            "description": "API development and testing platform",
            "category": "development",
            "official_website": "https://www.postman.com/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Postman.Postman", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "postman", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "postman", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "postman", "priority": 10},
            ]
        },
        {
            "identifier": "jetbrains.intellij",
            "name": "JetBrains IntelliJ IDEA",
            "description": "Integrated development environment for Java and other languages",
            "category": "development",
            "official_website": "https://www.jetbrains.com/idea/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "JetBrains.IntelliJIDEA.Community", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "intellijidea-community", "priority": 5},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "intellij-idea-ce", "priority": 10},
            ]
        },

        # Browsers
        {
            "identifier": "google.chrome",
            "name": "Google Chrome",
            "description": "Fast and secure web browser",
            "category": "browser",
            "official_website": "https://www.google.com/chrome/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Google.Chrome", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "googlechrome", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "google-chrome-stable", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "google-chrome", "priority": 10},
            ]
        },
        {
            "identifier": "mozilla.firefox",
            "name": "Mozilla Firefox",
            "description": "Free and open-source web browser",
            "category": "browser",
            "official_website": "https://www.mozilla.org/firefox/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Mozilla.Firefox", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "firefox", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "firefox", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "firefox", "priority": 10},
            ]
        },
        {
            "identifier": "microsoft.edge",
            "name": "Microsoft Edge",
            "description": "Modern web browser from Microsoft",
            "category": "browser",
            "official_website": "https://www.microsoft.com/edge",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Microsoft.Edge", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "microsoft-edge", "priority": 5},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "microsoft-edge", "priority": 10},
            ]
        },

        # Communication
        {
            "identifier": "slack.slack",
            "name": "Slack",
            "description": "Team communication and collaboration platform",
            "category": "communication",
            "official_website": "https://slack.com/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "SlackTechnologies.Slack", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "slack", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "slack-desktop", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "slack", "priority": 10},
            ]
        },
        {
            "identifier": "discord.discord",
            "name": "Discord",
            "description": "Voice, video, and text communication platform",
            "category": "communication",
            "official_website": "https://discord.com/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Discord.Discord", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "discord", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "discord", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "discord", "priority": 10},
            ]
        },
        {
            "identifier": "zoom.zoom",
            "name": "Zoom",
            "description": "Video conferencing and online meetings platform",
            "category": "communication",
            "official_website": "https://zoom.us/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Zoom.Zoom", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "zoom", "priority": 5},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "zoom", "priority": 10},
            ]
        },

        # Productivity
        {
            "identifier": "notion.notion",
            "name": "Notion",
            "description": "All-in-one workspace for notes, docs, and collaboration",
            "category": "productivity",
            "official_website": "https://www.notion.so/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Notion.Notion", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "notion", "priority": 5},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "notion", "priority": 10},
            ]
        },
        {
            "identifier": "obsidian.obsidian",
            "name": "Obsidian",
            "description": "Powerful knowledge base that works on top of local Markdown files",
            "category": "productivity",
            "official_website": "https://obsidian.md/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Obsidian.Obsidian", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "obsidian", "priority": 5},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "obsidian", "priority": 10},
            ]
        },
        {
            "identifier": "1password.1password",
            "name": "1Password",
            "description": "Password manager and secure digital vault",
            "category": "security",
            "official_website": "https://1password.com/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "AgileBits.1Password", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "1password", "priority": 5},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "1password", "priority": 10},
            ]
        },

        # Media
        {
            "identifier": "videolan.vlc",
            "name": "VLC Media Player",
            "description": "Free and open-source multimedia player",
            "category": "media",
            "official_website": "https://www.videolan.org/vlc/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "VideoLAN.VLC", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "vlc", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "vlc", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "vlc", "priority": 10},
            ]
        },
        {
            "identifier": "spotify.spotify",
            "name": "Spotify",
            "description": "Digital music streaming service",
            "category": "media",
            "official_website": "https://www.spotify.com/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "Spotify.Spotify", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "spotify", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "spotify-client", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "spotify", "priority": 10},
            ]
        },

        # Utilities
        {
            "identifier": "7zip.7zip",
            "name": "7-Zip",
            "description": "File archiver with high compression ratio",
            "category": "utility",
            "official_website": "https://www.7-zip.org/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "7zip.7zip", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "7zip", "priority": 5},
            ]
        },
        {
            "identifier": "winrar.winrar",
            "name": "WinRAR",
            "description": "File archiver utility for Windows",
            "category": "utility",
            "official_website": "https://www.win-rar.com/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "RARLab.WinRAR", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "winrar", "priority": 5},
            ]
        },
        {
            "identifier": "gnu.wget",
            "name": "wget",
            "description": "Command-line utility for downloading files from the web",
            "category": "utility",
            "official_website": "https://www.gnu.org/software/wget/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "GnuWin32.Wget", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "wget", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "wget", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "wget", "priority": 10},
            ]
        },
        {
            "identifier": "curl.curl",
            "name": "curl",
            "description": "Command-line tool for transferring data with URLs",
            "category": "utility",
            "official_website": "https://curl.se/",
            "methods": [
                {"platform": "windows", "method_type": "package_manager", "package_manager": "winget", "package_name": "cURL.cURL", "priority": 10},
                {"platform": "windows", "method_type": "package_manager", "package_manager": "chocolatey", "package_name": "curl", "priority": 5},
                {"platform": "linux", "method_type": "package_manager", "package_manager": "apt", "package_name": "curl", "priority": 10},
                {"platform": "macos", "method_type": "package_manager", "package_manager": "brew", "package_name": "curl", "priority": 10},
            ]
        },
    ]

    # Add software to database
    for software_data in software_list:
        # Check if software already exists
        existing = db.query(Software).filter(Software.name == software_data["name"]).first()
        if existing:
            continue

        # Create software
        methods = software_data.pop("methods")
        software = Software(
            **software_data,
            is_curated=True,
            is_active=True
        )
        db.add(software)
        db.flush()  # Get the software ID

        # Add installation methods
        for method_data in methods:
            method = InstallationMethod(
                software_id=software.id,
                **method_data
            )
            db.add(method)

    db.commit()
    print(f"Seeded {len(software_list)} software packages")


def seed_collections(db: Session):
    """
    Seed the database with common software collections/templates.
    """
    # Get or create a system user for public collections
    system_user = db.query(User).filter(User.email == "system@cloudpcsetup.local").first()
    if not system_user:
        system_user = User(
            id=uuid.UUID("00000000-0000-0000-0000-000000000000"),
            email="system@cloudpcsetup.local",
            username="System",
            oauth_provider="system",
            oauth_id="system",
            is_active=True
        )
        db.add(system_user)
        db.flush()

    # Helper function to get software by identifier
    def get_software_by_identifier(identifier: str):
        return db.query(Software).filter(Software.identifier == identifier).first()

    collections_data = [
        {
            "name": "Frontend Development",
            "description": "Essential tools for modern frontend development with JavaScript/TypeScript",
            "category": "frontend",
            "is_public": True,
            "is_featured": True,
            "software": ["microsoft.vscode", "nodejs.nodejs", "git.git", "google.chrome", "mozilla.firefox"]
        },
        {
            "name": "Backend Development - Python",
            "description": "Complete stack for Python backend development",
            "category": "backend",
            "is_public": True,
            "is_featured": True,
            "software": ["microsoft.vscode", "python.python", "git.git", "docker.desktop", "postman.postman", "postgresql.postgresql"]
        },
        {
            "name": "Backend Development - Node.js",
            "description": "Complete stack for Node.js backend development",
            "category": "backend",
            "is_public": True,
            "is_featured": True,
            "software": ["microsoft.vscode", "nodejs.nodejs", "git.git", "docker.desktop", "postman.postman", "mongodb.compass"]
        },
        {
            "name": "Full Stack Development",
            "description": "Everything you need for full stack web development",
            "category": "fullstack",
            "is_public": True,
            "is_featured": True,
            "software": ["microsoft.vscode", "nodejs.nodejs", "python.python", "git.git", "docker.desktop", "postman.postman", "google.chrome", "postgresql.postgresql"]
        },
        {
            "name": "Data Science & ML",
            "description": "Tools for data science, machine learning, and analytics",
            "category": "data-science",
            "is_public": True,
            "is_featured": True,
            "software": ["python.python", "microsoft.vscode", "git.git", "jupyter.notebook"]
        },
        {
            "name": "DevOps Engineer",
            "description": "Essential tools for DevOps and infrastructure management",
            "category": "devops",
            "is_public": True,
            "is_featured": True,
            "software": ["docker.desktop", "git.git", "microsoft.vscode", "postman.postman", "kubernetes.kubectl"]
        },
        {
            "name": "Java Development",
            "description": "Complete Java development environment",
            "category": "backend",
            "is_public": True,
            "is_featured": True,
            "software": ["jetbrains.intellij", "git.git", "docker.desktop", "postman.postman"]
        },
        {
            "name": "Content Creator",
            "description": "Tools for video editing, streaming, and content creation",
            "category": "content",
            "is_public": True,
            "is_featured": False,
            "software": ["obs.studio", "videolan.vlc", "google.chrome", "discord.discord"]
        },
        {
            "name": "Essential Apps",
            "description": "Must-have applications for any new PC setup",
            "category": "essentials",
            "is_public": True,
            "is_featured": True,
            "software": ["google.chrome", "7zip.7zip", "videolan.vlc", "notion.notion", "slack.slack"]
        }
    ]

    for collection_data in collections_data:
        software_identifiers = collection_data.pop("software")

        # Create collection
        collection = SoftwareCollection(
            **collection_data,
            created_by=system_user.id
        )
        db.add(collection)
        db.flush()  # Get the collection ID

        # Add software to collection
        display_order = 0
        for software_name in software_names:
            software = get_software_by_name(software_name)
            if software:
                collection_software = CollectionSoftware(
                    collection_id=collection.id,
                    software_id=software.id,
                    display_order=display_order
                )
                db.add(collection_software)
                display_order += 1

    db.commit()
    print(f"Seeded {len(collections_data)} software collections")


if __name__ == "__main__":
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        seed_software(db)
        seed_collections(db)
    finally:
        db.close()
