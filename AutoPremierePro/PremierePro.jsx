// Get all the relevent data before continuing onto the rest of the script using relative pathing
// Audio file
var scriptFolder = File($.fileName).parent;
var relativeAudioFilePath = scriptFolder + "/savedAudioFile.txt";

var audioFile = new File(relativeAudioFilePath);

if (audioFile.open("r")){
    var audioContent = audioFile.read();
    audioFile.close();
    $.writeln("File content: "+audioContent);
} else{
    $.writeln("Failed to read file");
}

//Premiere project file
var relativePremiereFilePath = scriptFolder + "/savedPremierePath.txt";

var premiereFile = new File(relativePremiereFilePath);

if(premiereFile.open("r")){
    var premiereContent = premiereFile.read();
    premiereFile.close();
    $.writeln("File content: "+premiereContent);
} else{
    $.writeln("Failed to read file");
}






// Define the path where the new project will be saved
var projectPath = premiereContent; 

// Create a new project and save it at the specified location
var newProject = app.newProject(projectPath);


// make a function to generate random numbers
function getRandomInt(min, max) {
    return Math.floor(Math.random() * (max - min + 1)) + min;
}

var project = app.project;

//allows to do a lot
app.enableQE();

// create an array of avaliable clips to make the sequence
var clipsToChooseFrom = [
    "C:\\Users\\royod\\Documents\\premiere\\bloons footage tiktok\\BTD-erosion.mp4",
    "C:\\Users\\royod\\Documents\\premiere\\bloons footage tiktok\\BTD-Frozen-Over.mp4",
    "C:\\Users\\royod\\Documents\\premiere\\bloons footage tiktok\\BTD-Tinkerton.mp4"
    ];


//generate the random clip that will be used in the tiktok
var randomInt = getRandomInt(0,2);
var selectedClip = [
    clipsToChooseFrom[randomInt],
    "C:\\Users\\royod\\Documents\\premiere\\TikTok assets\\redditTemplateWithName.png",
    "C:\\Users\\royod\\Documents\\premiere\\TikTok assets\\follow animation final.mp4",
    audioContent
    ];
project.importFiles(selectedClip, true, project.rootItem, false)

//create a new sequence using the clip selected from the above lines to get the correct aspect ratio
var sequence = project.createNewSequenceFromClips("tikTokSequence", app.project.rootItem.children[0], project.rootItem);

//adding the necessary video tracks for all elements
var qeSequence = qe.project.getActiveSequence(0);
qeSequence.addTracks(2,3,0,0);

sequence.videoTracks[1].insertClip(app.project.rootItem.children[1],0);
sequence.videoTracks[4].insertClip(app.project.rootItem.children[2],0);
sequence.audioTracks[1].insertClip(app.project.rootItem.children[3],0);

//adds the ultra key effect to the follow animation
var followClip = qe.project.getActiveSequence(0).getVideoTrackAt(4).getItemAt(0);
followClip.addVideoEffect(qe.project.getVideoEffectByName("Ultra Key"));

//making the follow animation bigger on the screen
project.activeSequence.videoTracks[4].clips[0].components[1].properties[1].setValue(300, true);

//keying out the green from the background
//I have no idea how i found the number that works for this, trial and error
project.activeSequence.videoTracks[4].clips[0].components[2].properties[2].setValue(888888888888)
