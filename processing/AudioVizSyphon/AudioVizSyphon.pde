import ddf.minim.*;
import ddf.minim.analysis.*;
import codeanticode.syphon.*;

Minim minim;
AudioInput in;
FFT fft;
SyphonServer syphon;

int bands = 1024;

// Channels (0..1)
float rms, low, mid, high, centroid, onset, pulse;
float pulseDecay = 0.85;

// Ribbon history
int histLen = 420;
float[] histLow = new float[histLen];
float[] histRms = new float[histLen];
float[] histHigh = new float[histLen];
int histIdx = 0;

float prevEnergy = 0;
float scroll = 0;

void settings() { size(1920, 1080, P3D); }

void setup() {
  frameRate(60);
  minim = new Minim(this);
  in = minim.getLineIn(Minim.MONO, 2048, 44100.0);
  fft = new FFT(in.bufferSize(), in.sampleRate());
  fft.window(FFT.HAMMING);
  syphon = new SyphonServer(this, "AudioVizSyphon");
}

void draw() {
  analyzeAudio();
  pushHistory();

  background(0);

  float camZ = 820;
  camera(width*0.5, height*0.5, camZ,
         width*0.5, height*0.5, 0,
         0, 1, 0);

  float hit = pulse;
  ambientLight(30, 30, 30);
  directionalLight(120 + 135*hit, 120 + 135*hit, 120 + 135*hit, 0, -1, -0.3);

  translate(width*0.5, height*0.55, 0);

  scroll += 6.0; // px per frame

  drawRibbon();
  drawFilaments();

  syphon.sendScreen();
}

void analyzeAudio() {
  float e = 0;
  for (int i=0; i<in.bufferSize(); i++) {
    float s = in.left.get(i);
    e += s*s;
  }
  e = sqrt(e / in.bufferSize());
  rms = clamp01(map(e, 0.0, 0.25, 0, 1));

  fft.forward(in.left);
  low  = bandEnergy(20, 180);
  mid  = bandEnergy(180, 2000);
  high = bandEnergy(2000, 12000);
  centroid = spectralCentroidApprox();

  float d = max(0, rms - prevEnergy);
  prevEnergy = lerp(prevEnergy, rms, 0.2);
  onset = clamp01(map(d, 0.0, 0.15, 0, 1));

  pulse = max(onset, pulse * pulseDecay);
}

float bandEnergy(float f0, float f1) {
  int i0 = max(0, int(fft.freqToIndex(f0)));
  int i1 = min(bands-1, int(fft.freqToIndex(f1)));
  float sum = 0;
  for (int i=i0; i<=i1; i++) sum += fft.getBand(i);
  return clamp01(map(sum, 0, 60, 0, 1));
}

float spectralCentroidApprox() {
  float num = 0, den = 0;
  for (int i=0; i<bands; i++) {
    float mag = fft.getBand(i);
    float f = fft.indexToFreq(i);
    num += f * mag;
    den += mag;
  }
  float c = (den > 0) ? (num / den) : 0;
  return clamp01(map(c, 200, 6000, 0, 1));
}

void pushHistory() {
  histLow[histIdx] = low;
  histRms[histIdx] = rms;
  histHigh[histIdx] = high;
  histIdx = (histIdx + 1) % histLen;
}

void drawRibbon() {
  noStroke();
  float g = 40 + 180*pulse;
  fill(g, g, g);

  float ribbonW = 280;
  float zScale = 220;

  beginShape(TRIANGLE_STRIP);
  for (int k=0; k<histLen; k++) {
    int idx = (histIdx + k) % histLen;
    float x = (k * 8) - scroll;
    float z = -histLow[idx] * zScale;
    vertex(x, -ribbonW, z);
    vertex(x,  ribbonW, z);
  }
  endShape();
}

void drawFilaments() {
  stroke(120 + 135*pulse);
  strokeWeight(1);
  noFill();

  float ribbonW = 280;
  float zScale = 220;

  int step = 6;
  for (int k=0; k<histLen; k+=step) {
    int idx = (histIdx + k) % histLen;
    float x = (k * 8) - scroll;
    float z = -histLow[idx] * zScale;

    int count = int(3 + 14 * histRms[idx]);
    float len = 20 + 160 * (histHigh[idx] + 0.8*pulse);

    for (int i=0; i<count; i++) {
      float y = random(-ribbonW, ribbonW);
      float jitter = (random(-1, 1)) * (18 * (centroid + pulse));
      line(x, y, z, x + jitter, y + jitter*0.4, z - len);
    }
  }
}

float clamp01(float v) { return max(0, min(1, v)); }

void stop() {
  in.close();
  minim.stop();
  super.stop();
}
