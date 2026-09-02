from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled

def fetch_youtube_video_transcript(video_id: str) -> list:
    try:
        # Instantiate the API class
        api = YouTubeTranscriptApi()
        
        # Call list() or list_transcripts() on the instance
        transcript_list = api.list(video_id)
        
        # Retrieve the English transcript object and fetch data
        fetched_transcript = transcript_list.find_transcript(['en']).fetch(preserve_formatting=True)
        
        # Filter out empty text chunks
        transcript =    " ".join([chunk.text for chunk in fetched_transcript if chunk.text.strip() != ''])
        print(f'Trascript fetched for youtube video_id: {video_id}')        
        return transcript
    except TranscriptsDisabled as e:
        raise ValueError(f'Transcript could not be fetched for youtube video_id: {video_id} : {e}')
 
if __name__=='__main__':
     transcript = fetch_youtube_video_transcript('O61gbmYZJmE')
     print(f'\n Transcript: \n {transcript}')
     