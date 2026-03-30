package com.smartattendance.controller;

import com.smartattendance.entity.Attendance;
import com.smartattendance.repository.AttendanceRepository;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/attendance")
@CrossOrigin
public class AttendanceController {

    private final AttendanceRepository repository;

    public AttendanceController(AttendanceRepository repository) {
        this.repository = repository;
    }

    @GetMapping
    public List<Attendance> getAllAttendance() {
        return repository.findAll();
    }
    @PostMapping
    public Attendance saveAttendance(@RequestBody Attendance attendance) {
       return repository.save(attendance);
    }
}
