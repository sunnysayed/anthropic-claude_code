# YouTube Video Manager

Automate renaming and permission updates for your weekly YouTube video uploads.

## Features

- **Batch Rename Videos**: Rename multiple videos based on a mapping file
- **Update Permissions**: Set video visibility (public, unlisted, or private)
- **CSV-Based Configuration**: Easy weekly updates using CSV files
- **GoPro Integration**: Designed for GoPro file naming convention (GX010430, etc.)
- **Safe Manual Login**: Uses undetected Chrome driver to avoid bot detection

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Make sure you have Chrome browser installed

## Quick Start

### Option 1: Using CSV File (Recommended for Weekly Use)

1. Copy the template and create your weekly mapping:
```bash
cp video_mapping_template.csv video_mapping.csv
```

2. Edit `video_mapping.csv` with your video information:
   - `old_name`: Current video title (or partial match)
   - `new_name`: Desired new title
   - `visibility`: public, unlisted, or private

3. Run the script:
```bash
python youtube_manager.py
```

### Option 2: Using Hardcoded Mapping

If you don't create a CSV file, the script will use the hardcoded mapping in the code.

## Usage

1. **Start the script**:
   ```bash
   python youtube_manager.py
   ```

2. **Login to YouTube**:
   - The browser will open automatically
   - Click "Sign In" and log into your Google account
   - Wait until you see the YouTube homepage
   - Press Enter in the terminal

3. **Verification**:
   - The script navigates to YouTube Studio automatically
   - It will show you the first 15 videos it can detect
   - Confirm you see your videos

4. **Processing**:
   - Press Enter to start batch processing
   - The script will:
     - Find each video by its old name
     - Rename it to the new name
     - Update visibility settings (if specified)
     - Save and move to the next video

5. **Completion**:
   - See summary of successful and failed videos
   - Press Enter to close the browser

## CSV Format

Your `video_mapping.csv` should have three columns:

```csv
old_name,new_name,visibility
GX010430,12/23 - EBL Session Court A - 1,unlisted
GX020430,12/23 - EBL Session Court A - 2,unlisted
```

**Columns:**
- `old_name`: Current video title (partial match works)
- `new_name`: New title for the video
- `visibility`: One of: `public`, `unlisted`, or `private` (leave empty to keep current)

## Weekly Workflow

For weekly uploads of ~20 videos:

1. **Upload videos to YouTube** (manually or with another tool)

2. **Update CSV file**:
   ```bash
   # Update video_mapping.csv with this week's data
   # Change date, file names, court assignments, etc.
   ```

3. **Run the script**:
   ```bash
   python youtube_manager.py
   ```

4. **Review results** and check any failed videos manually

## Naming Convention

This tool is designed for GoPro-style filenames:
- Pattern: `GX[0-9]{6}` (e.g., GX010430, GX020438)
- Maps to: `[Date] - [Event] [Court] - [Number]`
- Example: `12/23 - EBL Session Court A - 1`

You can customize this in your CSV file for any naming pattern.

## Troubleshooting

### Videos Not Found
- Make sure video titles match the `old_name` column (partial match works)
- Check that videos are visible in YouTube Studio > Content
- Videos might still be processing - wait a few minutes

### Browser Closes Unexpectedly
- Don't close the browser window manually
- If it crashes, restart the script

### Visibility Not Updating
- YouTube Studio UI sometimes changes - the script looks for standard elements
- You may need to update visibility manually for some videos

### Permission Errors
- Make sure you're logged into the correct YouTube channel
- Check that your account has permission to edit these videos

## Advanced: Customizing the Script

Edit `youtube_manager.py` to:
- Change the hardcoded mapping
- Adjust timing (if your connection is slow, increase `time.sleep()` values)
- Modify the naming convention
- Add additional metadata updates (description, tags, etc.)

## Tips

- **Keep browser visible**: Don't minimize - Selenium needs to interact with elements
- **Stable internet**: Script will fail if connection drops during processing
- **Test with a few videos first**: Create a small CSV with 2-3 videos to test
- **Review failed videos**: Some videos might need manual attention

## Support

For issues or questions, check:
- Selenium documentation: https://selenium-python.readthedocs.io/
- YouTube Studio UI changes might break selectors - may need updates

## License

Free to use and modify for your needs.
