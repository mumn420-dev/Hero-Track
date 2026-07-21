# HeroTrack - Kids Daily Routine & Monthly Progress

HeroTrack is a simple, intuitive desktop application built with Tkinter to help parents track their children's daily tasks and monitor their monthly progress. It features a clean interface, daily task management, weekly progress visualization, and monthly performance analytics.

## Features

*   **Child Registration:** Easily add and manage multiple child profiles.
*   **Daily Task Management:** Add, complete, edit, and remove daily tasks for each child.
*   **Weekly Progress Tracking:** Visualize daily and weekly task completion with progress bars and a circular progress indicator.
*   **Automatic Weekly Reset:** Tasks automatically reset at the start of each new week, with previous week's data archived.
*   **Monthly Performance Reports:** View aggregated monthly performance and weekly breakdown history for each child.
*   **Custom Avatars:** Personalize child profiles with custom images (requires Pillow).

## Installation

To run HeroTrack, you need Python 3 and the `Pillow` library. Follow these steps to set up the application:

1.  **Clone the repository (or download the files):**

    ```bash
    git clone https://github.com/YOUR_USERNAME/HeroTrack.git
    cd HeroTrack
    ```

2.  **Create a virtual environment (recommended):**

    ```bash
    python3 -m venv .venv
    source .venv/bin/activate  # On Windows, use `.venv\Scripts\activate`
    ```

3.  **Install dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

## Usage

To start the application, run the `main.py` script:

```bash
python3 main.py
```

### How to Use:

*   **Register a Child:** Enter a child's name in the input field at the top and click "✨ Register Profile" or press Enter.
*   **Add a Task:** For each child, enter a task in the input field next to their name and press Enter or click the "➕" button.
*   **Complete/Uncomplete a Task:** Click on a task pill to toggle its completion status.
*   **Edit a Task:** Double-click on a task pill to edit its name.
*   **Remove a Task:** Click the "✕" button next to a task to remove it.
*   **Reset Day:** Click "🔄 Reset Day" to clear all tasks for the current day for a specific child.
*   **View Monthly Report:** Click "📊 Monthly Report" in the top bar to see aggregated progress. Click "⬅️ Back to Daily Tasks" to return.
*   **Change Avatar:** Click "📷 Photo" under a child's name to select a custom profile picture.
*   **Edit Child Name:** Double-click on a child's name to edit it.
*   **Remove Child:** Click "❌ Remove" under a child's name to remove their profile.

## Contributing

Feel free to fork the repository, make improvements, and submit pull requests. For major changes, please open an issue first to discuss what you would like to change.

## License

This project is licensed under the MIT License - see the LICENSE file for details (if you choose to add one).
