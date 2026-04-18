#include <iostream>
#include <cstdlib> // For system()
#include <string>
#include <vector>
#include <filesystem> // For filesystem traversal
#include <random> // For random selection
#include <fstream> // For file reading
#include <regex>  // For parsing SRT times
#include <sstream> // For time conversion

namespace fs = std::filesystem;

std::pair<std::string, std::string> read_subtitle_prompt_details(const std::string& file_path) {
    std::ifstream file(file_path);
    if (!file.is_open()) {
        throw std::runtime_error("Could not open file: " + file_path);
    }

    std::string path;
    std::string end_time;

    // Read the first line (path) and second line (end time)
    std::getline(file, path);
    std::getline(file, end_time);

    file.close();

    if (path.empty() || end_time.empty()) {
        throw std::runtime_error("Invalid content in file: " + file_path);
    }

    // Escape the path for FFmpeg
    std::string subtitle_path_escaped = "E\\:";
    std::string rest_of_path = path.substr(2); // Remove the "E:" part

    for (size_t i = 0; i < rest_of_path.size(); ++i) {
        if (rest_of_path[i] == '\\') {
            subtitle_path_escaped += "\\\\"; // Escape the backslash
        } else {
            subtitle_path_escaped += rest_of_path[i];
        }
    }

    // Return escaped path and unmodified second line
    return {subtitle_path_escaped, end_time};
}




void add_subtitles(const std::string& temp_video_path, const std::string& subtitle_path, const std::string& output_path) {
    // Escape the path for FFmpeg
    std::string subtitle_path_escaped = "E\\:";
    std::string rest_of_path = subtitle_path.substr(2); // Remove the "E:" part

    for (size_t i = 0; i < rest_of_path.size(); ++i) {
        if (rest_of_path[i] == '\\') {
            subtitle_path_escaped += "\\\\"; // Escape the backslash
        } else {
            subtitle_path_escaped += rest_of_path[i];
        }
    }

    // Construct the FFmpeg command with properly quoted -vf argument to center subtitles and use the specified font and white stroke
    std::string command = "ffmpeg -i \"" + temp_video_path + "\" -vf \"subtitles='" + subtitle_path_escaped + ":force_style=FontName=Chantilly-Serial-Heavy,Alignment=10,Fontsize=32,PrimaryColour=&HFFFFFF&,OutlineColour=&H000000&,Outline=1'\" \"" + output_path + "\"";
    // Print the command to be executed
    std::cout << "Command to be executed: " << command << std::endl;

    int returnCode = std::system(command.c_str());
    if (returnCode != 0) {
        std::cerr << "Error executing command. Return code: " << returnCode << std::endl;
    } else {
        std::cout << "Subtitles added successfully!" << std::endl;
    }
}


void create_whole_video(const std::string& video_path, const std::string& audio_path, const std::string& overlay_video, const std::string& image_path, const std::string& subtitle_PROMPT, double subtitle_duration, const std::string& output_path) {
    // Construct the FFmpeg command
    std::string command = "ffmpeg -i " + video_path + " -i " + audio_path + " -i " + overlay_video + " -loop 1 -t " + std::to_string(subtitle_duration) + " -i " + image_path +
                          " -filter_complex \"[3:v]scale=iw:ih[image_scaled];" // Scale image
                          "[0:v][image_scaled]overlay=x=(main_w-overlay_w)/2:y=(main_h-overlay_h)/2:enable='between(t,0," + std::to_string(subtitle_duration) + ")'[video_with_image];" // Overlay image
                          "[video_with_image]subtitles='" + subtitle_PROMPT + ":force_style=Alignment=10,Fontsize=8,Fontname=Impact,MarginL=30,MarginR=30'[video_with_subtitles];" // Add subtitles
                          "[2:v]chromakey=0x00FF00:0.1:0.1[chromakeyed_overlay];" // Apply chromakey to overlay video
                          "[video_with_subtitles][chromakeyed_overlay]overlay=x=(main_w-overlay_w)/2:y=(main_h-overlay_h)/2:enable='between(t,0,2.5)'[final_video]\" " // Overlay greenscreen video
                          "-map [final_video] -map 1:a:0 -c:v libx264 -c:a aac -shortest " + output_path;

    // Execute the command
    std::cout << "Command to be executed: " << command << std::endl;

    int returnCode = std::system(command.c_str());
    if (returnCode != 0) {
        std::cerr << "Error executing command. Return code: " << returnCode << std::endl;
    } else {
        std::cout << "Video created successfully!" << std::endl;
    }
}

std::string get_random_video(const std::string& folder_path) {
    std::vector<std::string> video_files;

    // Iterate through the folder to find all video files
    for (const auto& entry : fs::directory_iterator(folder_path)) {
        if (entry.is_regular_file() && entry.path().extension() == ".mp4") {
            video_files.push_back(entry.path().string());
        }
    }

    if (video_files.empty()) {
        throw std::runtime_error("No video files found in the specified folder.");
    }

    // Generate a random index
    std::random_device rd;
    std::mt19937 gen(rd());
    std::uniform_int_distribution<> dis(0, video_files.size() - 1);

    std::string selected_video = video_files[dis(gen)];
    return selected_video;
}

std::string read_file_content(const std::string& file_path) {
    std::ifstream file(file_path);
    if (!file.is_open()) {
        throw std::runtime_error("Could not open file: " + file_path);
    }

    std::string content;
    std::getline(file, content);

    std::cout << "Content of text files: " << file_path << std::endl;
    std::cout << "Content of text files: " << content << std::endl;

    file.close();
    return content;
}

int main() {
    // Paths to the input files
    std::string video_folder_path = "E:\\AutoRedditTiktok\\videoFiles\\backgroundFootage";
    std::string audio_path = read_file_content("pathFolder/final_audio_path.txt");

    // Get subtitle_PROMPT path and duration
    auto [subtitle_PROMPT_path, subtitle_end_time] = read_subtitle_prompt_details("pathFolder/subtitles_PROMPT_path.txt");

    // Convert subtitle_end_time to seconds
    std::replace(subtitle_end_time.begin(), subtitle_end_time.end(), ',', '.');
    std::istringstream time_stream(subtitle_end_time);
    double hours, minutes, seconds;
    char delimiter;
    time_stream >> hours >> delimiter >> minutes >> delimiter >> seconds;
    double subtitle_duration = hours * 1 + minutes * 60 + seconds;

    std::string subtitle_SCRIPT = read_file_content("pathFolder/subtitles_SCRIPT_path.txt");

    std::string overlay_video_path = "E:\\AutoRedditTiktok\\videoFiles\\follow-animation-final.mp4";
    std::string image_path = "E:\\AutoRedditTiktok\\videoFiles\\redditTemplateWithName.png";

    // Output file paths
    std::string output_folder = read_file_content("pathFolder/saved_folder.txt");
    std::string temp_video_path = output_folder + "/tempVideo.mp4";
    std::string final_output = output_folder +  "/final_output.mp4";

    try {
        // Get a random video from the folder
        std::string video_path = get_random_video(video_folder_path);

        // Create the whole video
        create_whole_video(video_path, audio_path, overlay_video_path, image_path, subtitle_PROMPT_path, subtitle_duration, temp_video_path);

        // Add subtitles
        add_subtitles(temp_video_path, subtitle_SCRIPT, final_output);

    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }

    return 0;
}
