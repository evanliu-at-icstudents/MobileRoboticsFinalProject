1. This paper by Gupta et al
https://link.springer.com/chapter/10.1007/978-3-319-10584-0_23
2. https://www.mathworks.com/help/vision/ref/readapriltag.html

1. Research question: State your project as a specific question or hypothesis that your experiments can answer.
To what extent can mobile robotics effectively and practically be used to do the work of a professor attendance policy and how does it compare to public LLM sources?

2. Background: In about 300 words, summarize what you learned from your sources. What is the standard approach to this problem? Or at least how do the sources you look at try to solve things? What are their known strengths and weaknesses?
Learning Rich Features from RGB-D Images for Object Detection and Segmentation:

Gupta Paper
One of the main challenges in autonomous robot navigation is accurately interpreting the surrounding environment to identify obstacles and distinguish between navigable and non-navigable areas. In their paper, Learning Rich Features from RGB-D Images for Object Detection and Segmentation, Gupta et al. (2014) explore how combining color and depth information can improve a robot's understanding of its environment.
Traditional approaches discussed in the paper rely on object detection or semantic segmentation. Object detection identifies objects using bounding boxes, while semantic segmentation assigns a category to individual pixels. However, bounding boxes do not necessarily capture the exact shape of an obstacle, and semantic segmentation does not distinguish between individual objects of the same category.
The authors propose an improved approach using convolutional neural networks (CNNs) and a depth encoding technique called HHA. Rather than processing raw depth measurements alone, HHA incorporates horizontal disparity, height above the ground, and surface orientation relative to gravity. This provides additional spatial information that helps distinguish objects and environmental surfaces. The researchers also use a random forest classifier to identify individual object boundaries. Their approach achieved an average object detection precision of 37.3%, representing a 56% relative improvement over previous methods.
A major strength of this approach is its ability to combine visual and geometric information, allowing for a more detailed understanding of cluttered indoor environments. However, the approach also has limitations, including limited training data, potential overfitting, and computational requirements. The researchers found that excessive use of synthetic training data could actually reduce performance because the generated environments did not accurately represent real-world conditions.
These findings are relevant to our TurtleBot project because developing an effective cost map requires accurately identifying obstacles and understanding the surrounding environment. Although implementing the complete neural network approach may be beyond the scope of our project, we can apply the underlying concept of using spatial information to represent obstacles and support autonomous navigation and collision avoidance.


3. Your approach: Describe what you will implement. Name the algorithms, ROS~2 packages, and nodes you expect to use, and say which parts you will write yourself and which you will reuse.
We will implement a public LLM, OpenCV for AprilTag and/or YOLO, and an RGBD camera. The part we will write ourselves is the algorithm for comparing student to seat for the RGBD.

4. Minimum viable project: What is the least you commit to delivering? 
Recognize a person

5. Stretch goal: What will you attempt if the MVP goes well?
Facial recognition and so this way, a professor will not have to submit seating chart.

6. Risks: List the three biggest risks to your project (technical, hardware, or time). For each, say how you will reduce the risk or what your fallback is. For example, if you have three finals next week, that would be a time risk. If you're worried about using too much compute and running out of RAM, that's a hardware risk.
Privacy issues
Accuracy
Logistics
7. Timeline: Give a work plan from now until to the final demo. When do you want to have certain components done? If you have a teammate, say who is responsible for what.
make interface for professor to input class seating(this could be anything or literally an array in the program)
3 ideas: AprilTag, Object Recognition with RGBD, Using LLM API
1. AprilTag:
List out a 1-1 for Tag to Student.
At the beginning of class students hold AprilTag, robot/camera takes photo
Determine which students are present
Return attendance
2. Object Recognition with RGBD:
Take photo of class
Draw bounding boxes around people
Determine positions of people using RGBD.
Compare with seating chart
Return attendance
Stretch Goal: Facial Recognition meaning no seating chart required.
3. LLM API:
Take photo of class
Give AI access to seating chart and the photo and prompt which students are present
Return attendance
