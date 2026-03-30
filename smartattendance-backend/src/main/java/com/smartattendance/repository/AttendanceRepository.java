package com.smartattendance.repository;

import java.time.LocalDate;
import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

import com.smartattendance.entity.Attendance;
import com.smartattendance.entity.Student;

public interface AttendanceRepository extends JpaRepository<Attendance, Integer> {

    Optional<Attendance> findByStudentAndDate(Student student, LocalDate date);
}