const path = require('path');
const fs = require('fs');

// Add this new endpoint
app.get('/get-profile-data', (req, res) => {
  try {
    const profilePath = path.join(__dirname, 'uploads', 'xyz.js');
    const fileContent = fs.readFileSync(profilePath, 'utf8');
    
    // Extract the PROFILE object from the file content
    const profileMatch = fileContent.match(/const PROFILE = ({[\s\S]*?});/);
    if (!profileMatch) {
      throw new Error('Could not find PROFILE object in file');
    }
    
    // Convert the string to a JavaScript object
    const profileData = eval(`(${profileMatch[1]})`);
    res.json(profileData);
  } catch (error) {
    console.error('Error reading profile data:', error);
    res.status(500).json({ error: 'Failed to read profile data' });
  }
}); 