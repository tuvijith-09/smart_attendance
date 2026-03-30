package com.smartattendance.controller;

import java.time.LocalDate;
import java.time.LocalTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

import com.smartattendance.entity.Attendance;
import com.smartattendance.entity.Student;
import com.smartattendance.repository.AttendanceRepository;
import com.smartattendance.repository.StudentRepository;

@Controller
public class PageController {

    @Autowired
    private StudentRepository studentRepository;

    @Autowired
    private AttendanceRepository attendanceRepository;

    @Autowired
    private RestTemplate restTemplate;

    // Home Page
    @GetMapping("/")
    public String home() {
        return "upload";
    }

    // Upload & Process Multiple Images
    @PostMapping("/upload")
    public String processAttendance(@RequestParam("file") MultipartFile[] files,
                                    Model model) throws Exception {

        String flaskUrl = "http://127.0.0.1:5000/recognize";

        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();

        // Add all selected images to request
        for (MultipartFile file : files) {

            if (file.isEmpty()) continue;

            ByteArrayResource resource = new ByteArrayResource(file.getBytes()) {
                @Override
                public String getFilename() {
                    return file.getOriginalFilename();
                }
            };

            body.add("file", resource);
        }

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.MULTIPART_FORM_DATA);

        HttpEntity<MultiValueMap<String, Object>> requestEntity =
                new HttpEntity<>(body, headers);

        // Send images to Flask
        ResponseEntity<Map> response =
                restTemplate.postForEntity(flaskUrl, requestEntity, Map.class);

        Map responseBody = response.getBody();

        System.out.println("FULL RESPONSE FROM FLASK: " + responseBody);

        List<String> recognizedPRNs =
                (List<String>) responseBody.get("recognized_prns");

        Integer unknownCount =
                (Integer) responseBody.get("unknown_count");

        LocalDate today = LocalDate.now();
        LocalTime now = LocalTime.now();

        List<Attendance> attendanceList = new ArrayList<>();

        List<Student> allStudents = studentRepository.findAll();

        for (Student student : allStudents) {

            Optional<Attendance> existing =
                    attendanceRepository.findByStudentAndDate(student, today);

            Attendance attendance;

            if (existing.isPresent()) {
                attendance = existing.get();
            } else {
                attendance = new Attendance();
                attendance.setStudent(student);
                attendance.setDate(today);
            }

            attendance.setTime(now);

            boolean isPresent = false;

            if (recognizedPRNs != null) {
                for (String prnFromFlask : recognizedPRNs) {
                    if (student.getPRN().equalsIgnoreCase(prnFromFlask)) {
                        isPresent = true;
                        break;
                    }
                }
            }

            if (isPresent) {
                attendance.setStatus(Attendance.Status.Present);
            } else {
                attendance.setStatus(Attendance.Status.Absent);
            }

            attendanceRepository.save(attendance);
            attendanceList.add(attendance);
        }

        model.addAttribute("attendanceList", attendanceList);
        model.addAttribute("unknownCount", unknownCount);

        return "result";
    }
}